"""Shopper delivery-address and delivery-charge tools."""

import re
from typing import Any, Dict, Optional

from strands import ToolContext, tool

from tools.base import _EcomToolBase

#: address fields the shopper can never change
_ADDRESS_LOCKED = frozenset({"_id", "id", "userId", "user", "createdAt", "updatedAt"})
_ADDRESS_REQUIRED = ("name", "phone", "pincode", "addressLine1", "city")
_ADDRESS_TYPES = ("home", "work")


def _validate_address(
    fields: Dict[str, Any], *, require_all: bool
) -> Optional[Dict[str, str]]:
    """Validate and normalise an address dict in place; return field errors or None."""
    problems: Dict[str, str] = {}
    if require_all:
        for key in _ADDRESS_REQUIRED:
            if not str(fields.get(key) or "").strip():
                problems[key] = "required"
    for key in ("phone", "alternatePhone"):
        if fields.get(key):
            digits = re.sub(r"[\s\-+]", "", str(fields[key]))
            digits = (
                digits[-10:] if digits.startswith("91") and len(digits) == 12 else digits
            )
            if not re.fullmatch(r"[6-9]\d{9}", digits):
                problems[key] = "must be a 10-digit mobile number"
            else:
                fields[key] = digits
    if fields.get("pincode") and not re.fullmatch(
        r"\d{6}", str(fields["pincode"]).strip()
    ):
        problems["pincode"] = "must be 6 digits"
    elif fields.get("pincode"):
        fields["pincode"] = str(fields["pincode"]).strip()
    if fields.get("addressType"):
        fields["addressType"] = str(fields["addressType"]).strip().lower()
        if fields["addressType"] not in _ADDRESS_TYPES:
            problems["addressType"] = "must be home or work"
    return problems or None


class AddressTools(_EcomToolBase):
    """Shopper delivery addresses and delivery-charge lookup."""

    @tool(context=True, name="ecom_add_address")
    def add_address(self, address: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Add a delivery address for the signed-in user.

        PUT /user-address (auth).

        Args:
            address: {"name", "phone", "pincode", "addressLine1", "city" (all
                required), "area", "state", "landMark", "additionalInfo",
                "alternatePhone", "addressType": "home"|"work"}. userId is added
                automatically.
        """
        body = dict(address or {})
        problems = _validate_address(body, require_all=True)
        if problems:
            return self.responses.fail(
                "invalid_address",
                message="Ask the user to correct these fields.",
                data={"fields": problems},
            ).to_dict()
        user = self._data(tool_context).get(self.AUTH_STATE_KEY, {}).get("user") or {}
        user_id = user.get("_id") or user.get("id")
        if user_id:
            body["userId"] = user_id
        body.setdefault("addressType", "home")
        return self._call(tool_context, "PUT", "/user-address", payload=body)

    @tool(context=True, name="ecom_update_address")
    def update_address(
        self, address_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a saved address.

        PATCH /user-address/:addressId (auth).

        Args:
            address_id: Target address id.
            updates: Partial address fields to change.
        """
        changes = {k: v for k, v in (updates or {}).items() if k not in _ADDRESS_LOCKED}
        if not changes:
            return self.responses.fail(
                "no_updates",
                message="Provide at least one address field to change.",
            ).to_dict()
        problems = _validate_address(changes, require_all=False)
        if problems:
            return self.responses.fail(
                "invalid_address",
                message="Ask the user to correct these fields.",
                data={"fields": problems},
            ).to_dict()
        # The web app PATCHes the whole address, so merge onto the saved copy.
        payload = {**(self._find_address(tool_context, address_id) or {}), **changes}
        return self._call(
            tool_context, "PATCH", f"/user-address/{address_id}", payload=payload
        )

    def _find_address(
        self, tool_context: ToolContext, address_id: str
    ) -> Optional[Dict[str, Any]]:
        listing = self.get_addresses._tool_func(tool_context)
        rows = listing
        while isinstance(rows, dict):
            if rows.get("error") or rows.get("success") is False:
                return None
            rows = next(
                (rows[k] for k in ("data", "addresses", "result") if k in rows), None
            )
        for row in rows if isinstance(rows, list) else []:
            if isinstance(row, dict) and str(row.get("_id") or row.get("id")) == str(
                address_id
            ):
                return row
        return None

    @tool(context=True, name="ecom_delete_address")
    def delete_address(self, address_id: str, tool_context: ToolContext) -> Any:
        """Delete a saved address.

        DELETE /user-address/:addressId (auth).

        Args:
            address_id: Target address id.
        """
        return self._call(tool_context, "DELETE", f"/user-address/{address_id}")

    @tool(context=True, name="ecom_get_addresses")
    def get_addresses(self, tool_context: ToolContext) -> Any:
        """List the signed-in user's saved addresses.

        GET /user-address?userId=<id> (auth) — the web app always sends userId.
        """
        user = self._data(tool_context).get(self.AUTH_STATE_KEY, {}).get("user") or {}
        user_id = user.get("_id") or user.get("id")
        params = {"userId": user_id} if user_id else None
        return self._call(tool_context, "GET", "/user-address", params=params)

    @tool(context=True, name="ecom_get_default_address")
    def get_default_address(self, tool_context: ToolContext) -> Any:
        """Get the signed-in user's default delivery address.

        GET /my-default-address (auth).
        """
        return self._call(tool_context, "GET", "/my-default-address")

    @tool(context=True, name="ecom_get_delivery_charges")
    def get_delivery_charges(
        self, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Calculate delivery charges for a cart/address.

        POST /delivery-charges (auth).

        Args:
            payload: e.g. {"addressId": "...", "shopId": "...", "items": [...]}.
        """
        return self._call(
            tool_context, "POST", "/delivery-charges", payload=payload
        )
