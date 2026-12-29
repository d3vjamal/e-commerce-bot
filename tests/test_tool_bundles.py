from types import SimpleNamespace

import requests

from tools import ecommerce_tools
from tools.address import AddressTools
from tools.base import _EcomToolBase
from tools.bundles import (
    account_tools,
    auth_tools,
    browse_tools,
    build_ecommerce_toolset,
    cart_tools,
)
from tools.catalog import ProductTools
from tools.order_tools import order_tools
from tools.orders import OrderTools
from tools.support_tools import support_tools
from utils.logger_config import LoggerConfig


def _auth_ctx():
    state = SimpleNamespace(get=lambda _: {"auth_state": {"token": "jwt-1"}})
    return SimpleNamespace(agent=SimpleNamespace(state=state))


def test_all_tool_bundles_build_without_duplicates():
    lc = LoggerConfig()
    for factory in (
        auth_tools,
        browse_tools,
        cart_tools,
        account_tools,
        order_tools,
        support_tools,
    ):
        names = factory(lc).names()
        assert len(names) > 0
        assert len(names) == len(set(names)), f"duplicate tool in {factory.__name__}: {names}"

    all_tools = build_ecommerce_toolset(lc)
    assert len(all_tools) > 50


def test_ecommerce_tools_facade_reexports_domain_modules():
    assert ecommerce_tools.OrderTools is OrderTools
    assert ecommerce_tools.AddressTools is AddressTools
    assert ecommerce_tools.ProductTools is ProductTools
    assert ecommerce_tools.cart_tools is cart_tools


def test_ecom_tool_base_call_returns_api_response_envelope():
    lc = LoggerConfig()
    tool_grp = _EcomToolBase(lc)

    # Missing auth
    no_auth = tool_grp._call(None, "GET", "/my-orders", auth=True)
    assert no_auth["success"] is False and no_auth["error"] == "not_authenticated"

    # Success
    tool_grp.api = SimpleNamespace(request=lambda *a, **k: {"items": [1, 2]})
    ok = tool_grp._call(_auth_ctx(), "GET", "/my-orders")
    assert ok == {"success": True, "status_code": 200, "data": {"items": [1, 2]}}

    # Timeout
    def raise_timeout(*a, **k):
        raise requests.Timeout("slow")

    tool_grp.api = SimpleNamespace(request=raise_timeout)
    tout = tool_grp._call(_auth_ctx(), "GET", "/my-orders")
    assert tout["success"] is False and tout["error"] == "timeout"

    # HTTP 500
    def raise_500(*a, **k):
        resp = requests.Response()
        resp.status_code = 500
        resp.reason = "Server Error"
        resp._content = b'{"message": "boom"}'
        raise requests.HTTPError("500", response=resp)

    tool_grp.api = SimpleNamespace(request=raise_500)
    err = tool_grp._call(_auth_ctx(), "GET", "/my-orders")
    assert err["success"] is False and err["error"] == "http_500"
    assert err["status_code"] == 500 and err["message"] == "boom"
