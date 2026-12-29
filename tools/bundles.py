"""Aggregator and per-agent tool bundle selectors."""

from typing import Any, List

from tools.account import WishlistTools
from tools.address import AddressTools
from tools.admin import DashboardTools, LocationGroupTools, UploadTools
from tools.auth import UserAuthTools
from tools.base import ToolBundle, _pick
from tools.catalog import (
    BannerTools,
    CategoryTools,
    HomeFeedTools,
    ProductTools,
    ShopTools,
)
from tools.flow import FlowControlTools
from tools.orders import OrderTools
from tools.payments import CouponTools, PaymentTools, RazorpayTools

ECOMMERCE_TOOL_GROUPS = (
    UserAuthTools,
    ShopTools,
    AddressTools,
    UploadTools,
    CategoryTools,
    ProductTools,
    BannerTools,
    LocationGroupTools,
    PaymentTools,
    WishlistTools,
    OrderTools,
    HomeFeedTools,
    DashboardTools,
    RazorpayTools,
    CouponTools,
    FlowControlTools,
)


def build_ecommerce_toolset(logger_config) -> List[Any]:
    """Instantiate every tool group and return a flat list of Strands tools.

    Mostly useful for tests / introspection. Real agents take a curated
    subset via the selector helpers below.
    """
    tools: List[Any] = []
    for group_cls in ECOMMERCE_TOOL_GROUPS:
        tools.extend(group_cls(logger_config).tools())
    return tools


def auth_tools(logger_config) -> ToolBundle:
    ua = UserAuthTools(logger_config)
    return ToolBundle(
        [ua],
        _pick(
            ua,
            "login",
            "login_social",
            "register_user",
            "forgot_password",
            "verify_email",
            "resend_verification",
        ),
    )


def browse_tools(logger_config) -> ToolBundle:
    prod = ProductTools(logger_config)
    cat = CategoryTools(logger_config)
    shop = ShopTools(logger_config)
    banner = BannerTools(logger_config)
    feed = HomeFeedTools(logger_config)
    return ToolBundle(
        [prod, cat, shop, banner, feed],
        [
            *_pick(
                prod,
                "search_products",
                "search_products_by_address",
                "get_product_details",
                "get_product_options",
                "get_shop_products",
            ),
            *_pick(
                cat,
                "search_categories",
                "search_shop_categories",
                "search_sub_categories",
                "search_categories_with_sub",
                "get_sub_categories_by_category",
            ),
            *_pick(shop, "search_shops"),
            *_pick(banner, "search_banners"),
            *_pick(feed, "search_home_feeds"),
        ],
    )


def cart_tools(logger_config) -> ToolBundle:
    """Cart management plus the checkout flow (CartAgent owns both)."""
    prod = ProductTools(logger_config)
    addr = AddressTools(logger_config)
    coupon = CouponTools(logger_config)
    order = OrderTools(logger_config)
    rzp = RazorpayTools(logger_config)
    flow = FlowControlTools(logger_config)
    return ToolBundle(
        [prod, addr, coupon, order, rzp, flow],
        [
            *_pick(
                prod,
                "get_my_cart",
                "add_to_cart",
                "update_cart",
                "remove_from_cart",
                "get_product_details",
                "get_product_options",
            ),
            *_pick(
                addr,
                "get_addresses",
                "get_default_address",
                "add_address",
                "get_delivery_charges",
            ),
            *_pick(coupon, "validate_coupon"),
            *_pick(order, "place_order"),
            *_pick(
                rzp,
                "create_razorpay_order",
                "verify_razorpay_payment",
                "capture_razorpay_payment",
            ),
            *_pick(flow, "complete_task", "fail_task"),
        ],
    )


def account_tools(logger_config) -> ToolBundle:
    addr = AddressTools(logger_config)
    wish = WishlistTools(logger_config)
    ua = UserAuthTools(logger_config)
    flow = FlowControlTools(logger_config)
    return ToolBundle(
        [addr, wish, ua, flow],
        [
            *_pick(
                addr,
                "get_addresses",
                "add_address",
                "update_address",
                "delete_address",
                "get_default_address",
            ),
            *_pick(
                wish,
                "get_my_wishlist",
                "search_wishlists",
                "add_wishlist",
                "add_to_wishlist",
                "remove_from_wishlist",
            ),
            *_pick(ua, "get_user_details", "verify_account_email", "update_my_profile"),
            *_pick(flow, "complete_task", "fail_task"),
        ],
    )
