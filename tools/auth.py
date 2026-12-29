"""User account, authentication, password, and email-verification tools."""

from typing import Any, Dict, Optional

from strands import ToolContext, tool

from tools.base import _EcomToolBase


class UserAuthTools(_EcomToolBase):
    """User accounts, login, password, and email verification."""

    #: wrong-email attempts allowed before account changes are locked
    MAX_EMAIL_ATTEMPTS = 3

    #: fields a shopper may never set on their own profile
    PROTECTED_PROFILE_FIELDS = frozenset(
        {
            "_id",
            "id",
            "email",
            "password",
            "role",
            "roles",
            "status",
            "isVerified",
            "isEmailVerified",
            "isActive",
            "isAdmin",
            "token",
            "tokens",
        }
    )

    @tool(context=True, name="ecom_login")
    def login(self, credentials: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Authenticate a shopper and store the session token in agent state.

        POST /auth-user (public). Call this before any authenticated tool.

        Args:
            credentials: Login body expected by the API, e.g.
                {"email": "a@b.com", "password": "..."} or {"phone": "...", "otp": "..."}.
        """
        body = self._call(None, "POST", "/auth-user", auth=False, payload=credentials)
        return self._store_auth(body, tool_context)

    @tool(context=True, name="ecom_login_admin")
    def login_admin(
        self, credentials: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Authenticate an admin user and store the token in agent state.

        POST /auth-admin (public).

        Args:
            credentials: {"email": ..., "password": ...}.
        """
        body = self._call(None, "POST", "/auth-admin", auth=False, payload=credentials)
        return self._store_auth(body, tool_context)

    @tool(context=True, name="ecom_login_social")
    def login_social(
        self, social_payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Authenticate via a social provider token and store the session token.

        POST /auth-user-social (public).

        Args:
            social_payload: Provider payload, e.g. {"provider": "google", "idToken": "..."}.
        """
        body = self._call(
            None, "POST", "/auth-user-social", auth=False, payload=social_payload
        )
        return self._store_auth(body, tool_context)

    @tool(context=True, name="ecom_logout")
    def logout(self, tool_context: ToolContext) -> Any:
        """Clear the stored e-commerce session token from agent state (local only)."""
        data = self._data(tool_context)
        data.pop(self.AUTH_STATE_KEY, None)
        tool_context.agent.state.set("data", data)
        return self.responses.ok({"status": "logged_out"}).to_dict()

    @tool(name="ecom_register_user")
    def register_user(self, user: Dict[str, Any]) -> Any:
        """Register a new shopper account.

        PUT /register-user (public).

        Args:
            user: New-user body, e.g. {"name": ..., "email": ..., "password": ...}.
        """
        return self._call(None, "PUT", "/register-user", auth=False, payload=user)

    @tool(context=True, name="ecom_add_user")
    def add_user(self, user: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Create a user as an authenticated admin.

        PUT /users (auth).

        Args:
            user: New-user body.
        """
        return self._call(tool_context, "PUT", "/users", payload=user)

    @tool(context=True, name="ecom_update_user")
    def update_user(
        self, user_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a user's profile fields.

        PATCH /users/:userId (auth).

        Args:
            user_id: Target user id.
            updates: Partial user fields to change.
        """
        return self._call(
            tool_context, "PATCH", f"/users/{user_id}", payload=updates
        )

    @staticmethod
    def _find_email(body: Any) -> Optional[str]:
        """Pull an email address out of a user payload of unknown nesting."""
        if not isinstance(body, dict):
            return None
        value = body.get("email")
        if isinstance(value, str) and value:
            return value
        for key in ("data", "user", "result", "profile"):
            found = UserAuthTools._find_email(body.get(key))
            if found:
                return found
        return None

    def _is_email_verified(self, tool_context: ToolContext) -> bool:
        return bool(
            self._data(tool_context).get(self.AUTH_STATE_KEY, {}).get("email_verified")
        )

    @tool(context=True, name="ecom_verify_account_email")
    def verify_account_email(self, email: str, tool_context: ToolContext) -> Any:
        """Check the email address the user typed against the email linked to
        the signed-in account. Required once before profile changes.

        Args:
            email: The linked email address, exactly as the user typed it.
        """
        data = self._data(tool_context)
        auth = data.get(self.AUTH_STATE_KEY) or {}
        if auth.get("email_verified"):
            return self.responses.ok({"status": "verified"}).to_dict()
        if auth.get("email_attempts", 0) >= self.MAX_EMAIL_ATTEMPTS:
            return self.responses.fail(
                "too_many_attempts",
                message="Too many incorrect attempts. Account changes are locked for this session.",
            ).to_dict()
        user = auth.get("user") or {}
        linked = self._find_email(user)
        if not linked:
            user_id = user.get("_id") or user.get("id")
            if not user_id:
                return self.responses.fail(
                    "user_unknown",
                    message="Could not determine the signed-in user.",
                ).to_dict()
            details = self._call(tool_context, "GET", f"/user/{user_id}")
            if isinstance(details, dict) and details.get("success") is False:
                return details
            linked = self._find_email(details)
        if not linked:
            return self.responses.fail(
                "email_unavailable",
                message="Could not read the linked email for this account.",
            ).to_dict()
        if (email or "").strip().lower() != linked.strip().lower():
            auth["email_attempts"] = auth.get("email_attempts", 0) + 1
            data[self.AUTH_STATE_KEY] = auth
            tool_context.agent.state.set("data", data)
            return self.responses.fail(
                "email_mismatch",
                message="That email does not match the account. Do not reveal the real email.",
            ).to_dict()
        auth["email_verified"] = True
        data[self.AUTH_STATE_KEY] = auth
        tool_context.agent.state.set("data", data)
        return self.responses.ok({"status": "verified"}).to_dict()

    @tool(context=True, name="ecom_update_my_profile")
    def update_my_profile(
        self, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update the signed-in user's own profile (name, mobile / contact
        number, etc.). Email, password, role and verification fields cannot be
        changed here. The user id is taken from the session.

        PATCH /users/:userId (auth).

        Args:
            updates: Partial profile fields to change, e.g. {"phone": "..."}.
        """
        if not self._is_email_verified(tool_context):
            return self.responses.fail(
                "email_not_verified",
                message=(
                    "Ask the user for the email address linked to their account and "
                    "call ecom_verify_account_email before making this change."
                ),
            ).to_dict()
        user = self._data(tool_context).get(self.AUTH_STATE_KEY, {}).get("user") or {}
        user_id = user.get("_id") or user.get("id")
        if not user_id:
            return self.responses.fail(
                "user_unknown",
                message="Could not determine the signed-in user id.",
            ).to_dict()
        rejected = sorted(set(updates) & self.PROTECTED_PROFILE_FIELDS)
        if rejected or not updates:
            return self.responses.fail(
                "fields_not_allowed" if rejected else "no_updates",
                message="Email, password, role and verification cannot be changed here.",
                data={"rejected": rejected},
            ).to_dict()
        return self._call(
            tool_context, "PATCH", f"/users/{user_id}", payload=updates
        )

    @tool(context=True, name="ecom_update_user_return_tokens")
    def update_user_return_tokens(
        self, user_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a user and receive refreshed auth tokens; stores the new token.

        PATCH /users-return-tokens/:userId (auth).

        Args:
            user_id: Target user id.
            updates: Partial user fields to change.
        """
        body = self._call(
            tool_context,
            "PATCH",
            f"/users-return-tokens/{user_id}",
            payload=updates,
        )
        if isinstance(body, dict) and body.get("success") is False:
            return body
        token = self._extract_token(body)
        if token:
            data = self._data(tool_context)
            existing = data.get(self.AUTH_STATE_KEY, {})
            data[self.AUTH_STATE_KEY] = {
                "token": token,
                "user": self._extract_user(body) or existing.get("user"),
                "verification_status": "PASS",
            }
            tool_context.agent.state.set("data", data)
        return body

    @tool(context=True, name="ecom_delete_user")
    def delete_user(self, user_id: str, tool_context: ToolContext) -> Any:
        """Delete a user account.

        DELETE /users/:userId (auth).

        Args:
            user_id: Target user id.
        """
        return self._call(tool_context, "DELETE", f"/users/{user_id}")

    @tool(context=True, name="ecom_search_users")
    def search_users(
        self, tool_context: ToolContext, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Search / list users.

        GET /users (auth).

        Args:
            filters: Query params, e.g. {"search": "...", "page": 1, "limit": 20}.
        """
        return self._call(tool_context, "GET", "/users", params=filters)

    @tool(context=True, name="ecom_get_user_details")
    def get_user_details(self, user_id: str, tool_context: ToolContext) -> Any:
        """Get one user's full details.

        GET /user/:userId (auth).

        Args:
            user_id: Target user id.
        """
        return self._call(tool_context, "GET", f"/user/{user_id}")

    @tool(name="ecom_forgot_password")
    def forgot_password(self, payload: Dict[str, Any]) -> Any:
        """Start the forgot-password flow (sends a reset link/OTP).

        POST /forgot-password (public).

        Args:
            payload: {"email": "..."} (or as the API expects).
        """
        return self._call(None, "POST", "/forgot-password", auth=False, payload=payload)

    @tool(name="ecom_reset_password")
    def reset_password(self, payload: Dict[str, Any]) -> Any:
        """Complete a password reset with a token/OTP and a new password.

        POST /reset-password (public).

        Args:
            payload: {"token": "...", "password": "..."} (or as the API expects).
        """
        return self._call(None, "POST", "/reset-password", auth=False, payload=payload)

    @tool(name="ecom_verify_email")
    def verify_email(self, payload: Dict[str, Any]) -> Any:
        """Verify an email address with a verification token/code.

        POST /verify-email (public).

        Args:
            payload: {"token": "..."} or {"email": "...", "code": "..."}.
        """
        return self._call(None, "POST", "/verify-email", auth=False, payload=payload)

    @tool(name="ecom_resend_verification")
    def resend_verification(self, payload: Dict[str, Any]) -> Any:
        """Resend the email-verification message.

        POST /resend-verification (public).

        Args:
            payload: {"email": "..."}.
        """
        return self._call(
            None, "POST", "/resend-verification", auth=False, payload=payload
        )

    # -- internal --------------------------------------------------------

    @staticmethod
    def _extract_user(body: Any) -> Any:
        if not isinstance(body, dict):
            return None
        for key in ("user", "data", "result", "profile"):
            value = body.get(key)
            if isinstance(value, dict) and (
                value.get("_id") or value.get("id") or value.get("email")
            ):
                return value
        if body.get("_id") or body.get("email"):
            return body
        return None

    def _store_auth(self, body: Any, tool_context: ToolContext) -> Dict[str, Any]:
        if isinstance(body, dict) and (body.get("error") or body.get("success") is False):
            return body
        token = self._extract_token(body)
        if not token:
            self.logger.warning("[ecom] auth response had no recognisable token")
            return self.responses.fail(
                "no_token",
                message="Authentication response contained no token.",
                data={"response": body},
            ).to_dict()
        data = self._data(tool_context)
        data[self.AUTH_STATE_KEY] = {
            "token": token,
            "user": self._extract_user(body),
            "verification_status": "PASS",
        }
        tool_context.agent.state.set("data", data)
        self.logger.info("[ecom] session token stored in agent state (auth_state)")
        return self.responses.ok(
            {
                "status": "authenticated",
                "verification_status": "PASS",
                "user": data[self.AUTH_STATE_KEY]["user"],
            }
        ).to_dict()
