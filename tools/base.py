"""Shared base class and bundle helpers for Strands e-commerce tool groups.

Every REST tool call goes through :class:`_EcomToolBase._call`, which wraps the
result or failure into a unified :class:`utils.response.ApiResponse` dict::

    {"success": bool, "status_code": int | None, "data": Any,
     "message": str | None, "error": str | None}
"""

from typing import Any, Dict, List, Optional

from strands import ToolContext

from services.ecommerce_service import EcommerceService
from utils.logger import Logger
from utils.response import ResponseBuilder


class _EcomToolBase:
    """Shared helpers for every e-commerce tool group."""

    AUTH_STATE_KEY = "auth_state"

    def __init__(self, logger_config, api: Optional[EcommerceService] = None):
        self.logger = Logger(__name__, logger_config)
        self.api = api or EcommerceService(logger_config)
        self.responses = ResponseBuilder(logger_config)

    # -- state helpers ---------------------------------------------------

    @staticmethod
    def _data(tool_context: ToolContext) -> Dict[str, Any]:
        return tool_context.agent.state.get("data") or {}

    def _token(self, tool_context: ToolContext) -> Optional[str]:
        return self._data(tool_context).get(self.AUTH_STATE_KEY, {}).get("token")

    def _not_authenticated(self, message: Optional[str] = None) -> Dict[str, Any]:
        return self.responses.fail(
            "not_authenticated",
            message=message
            or "No session token is available. Ask the user to provide a fresh token.",
        ).to_dict()

    @staticmethod
    def _extract_token(body: Any) -> Optional[str]:
        """Best-effort pull of a JWT out of an auth response of unknown shape."""
        if not isinstance(body, dict):
            return None
        for key in (
            "token",
            "accessToken",
            "access_token",
            "jwt",
            "authToken",
            "idToken",
        ):
            value = body.get(key)
            if isinstance(value, str) and value:
                return value
        for container in ("tokens", "data", "result", "user", "auth", "payload"):
            nested = body.get(container)
            found = _EcomToolBase._extract_token(nested)
            if found:
                return found
        return None

    # -- request helper --------------------------------------------------

    def _call(
        self,
        tool_context: Optional[ToolContext],
        method: str,
        path: str,
        *,
        auth: bool = True,
        params: Optional[Dict[str, Any]] = None,
        payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        token = None
        if auth:
            if tool_context is None:
                return self._not_authenticated(
                    "No tool context available to read the auth token."
                )
            token = self._token(tool_context)
            if not token:
                return self._not_authenticated(
                    "This action needs a signed-in user. Ask the user for "
                    "credentials and call ecom_login first."
                )
        try:
            body = self.api.request(
                method, path, params=params, payload=payload, token=token
            )
        except Exception as exc:  # noqa: BLE001 - surface error to the LLM
            return self.responses.from_exception(exc).to_dict()
        return self.responses.ok(body).to_dict()

    # -- tool collection -------------------------------------------------

    def tools(self) -> List[Any]:
        """Return every ``@tool``-decorated method on this group."""
        collected = []
        for name in dir(self):
            if name.startswith("_"):
                continue
            attr = getattr(self, name, None)
            if attr is not None and hasattr(attr, "tool_spec"):
                collected.append(attr)
        return collected


def _pick(instance: _EcomToolBase, *method_names: str) -> List[Any]:
    """Return the named ``@tool`` methods off a group instance, in order."""
    picked = []
    for name in method_names:
        attr = getattr(instance, name)
        if not hasattr(attr, "tool_spec"):
            raise AttributeError(f"{type(instance).__name__}.{name} is not a @tool")
        picked.append(attr)
    return picked


class ToolBundle:
    """
    A curated set of tools for one specialist agent.

    Holds strong references to the underlying group instances (so their
    bound ``@tool`` methods stay alive for the agent's lifetime) and
    exposes the flat ``tools`` list to pass to ``Agent(tools=...)``.
    """

    def __init__(self, groups: List[_EcomToolBase], tools: List[Any]):
        self._groups = groups
        self.tools = tools

    def names(self) -> List[str]:
        return [t.tool_name for t in self.tools]
