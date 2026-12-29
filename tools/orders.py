"""Order creation, placement, tracking, and cancellation tools."""

from typing import Any, Dict, Optional

from strands import ToolContext, tool

from services.order_service import OrderService
from tools.base import _EcomToolBase


class OrderTools(_EcomToolBase):
    """Order creation, placement, tracking, and cancellation."""

    def __init__(self, logger_config):
        super().__init__(logger_config)
        self.orders = OrderService(logger_config, api=self.api)

    @tool(context=True, name="ecom_add_order")
    def add_order(self, order: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Create an order draft.

        PUT /orders (auth).

        Args:
            order: Order body.
        """
        return self._call(tool_context, "PUT", "/orders", payload=order)

    @tool(context=True, name="ecom_place_order")
    def place_order(self, order: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Place a new order from the user's cart. Call only after the user
        confirmed address, payment method and total.

        POST /place-orders (auth), validated through ``OrderService`` and
        returned as an ``ApiResponse`` dict.

        Args:
            order: {"addressId": "...", "paymentMethod": "COD"|"ONLINE",
                "couponCode": "...?"}.
        """
        token = self._token(tool_context)
        if not token:
            return self._not_authenticated()
        return self.orders.place_order(token, order).to_dict()

    @tool(context=True, name="ecom_update_order")
    def update_order(
        self, order_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update an order (e.g. status).

        PATCH /orders/:id (auth).

        Args:
            order_id: Target order id.
            updates: Partial fields, e.g. {"status": "PACKED"}.
        """
        return self._call(
            tool_context, "PATCH", f"/orders/{order_id}", payload=updates
        )

    @tool(context=True, name="ecom_delete_order")
    def delete_order(self, order_id: str, tool_context: ToolContext) -> Any:
        """Delete an order.

        DELETE /orders/:id (auth).

        Args:
            order_id: Target order id.
        """
        return self._call(tool_context, "DELETE", f"/orders/{order_id}")

    @tool(context=True, name="ecom_search_orders")
    def search_orders(
        self, tool_context: ToolContext, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Search / list orders (admin view).

        GET /orders (auth).

        Args:
            filters: Query params, e.g. {"status": "PLACED", "page": 1}.
        """
        return self._call(tool_context, "GET", "/orders", params=filters)

    @tool(context=True, name="ecom_get_my_orders")
    def get_my_orders(
        self, tool_context: ToolContext, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """List the signed-in user's own orders.

        GET /my-orders (auth).

        Args:
            filters: Query params, e.g. {"page": 1, "limit": 10}.
        """
        return self._call(tool_context, "GET", "/my-orders", params=filters)

    @tool(context=True, name="ecom_search_deliveryboy_orders")
    def search_deliveryboy_orders(
        self, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """List orders assigned to a delivery agent.

        POST /orders-for-deliveryboy (auth).

        Args:
            payload: Filter body, e.g. {"status": "OUT_FOR_DELIVERY"}.
        """
        return self._call(
            tool_context, "POST", "/orders-for-deliveryboy", payload=payload
        )

    @tool(context=True, name="ecom_get_order_details")
    def get_order_details(self, order_id: str, tool_context: ToolContext) -> Any:
        """Get one order's full details.

        GET /order-details/:id (auth).

        Args:
            order_id: Target order id.
        """
        return self._call(tool_context, "GET", f"/order-details/{order_id}")

    @tool(context=True, name="ecom_cancel_order_by_customer")
    def cancel_order_by_customer(
        self, order_id: str, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Cancel an order as the customer.

        POST /orders/:id/cancel-by-customer (auth).

        Args:
            order_id: Target order id.
            payload: e.g. {"reason": "..."}.
        """
        return self._call(
            tool_context,
            "POST",
            f"/orders/{order_id}/cancel-by-customer",
            payload=payload,
        )

    @tool(context=True, name="ecom_reject_cancel_order_by_admin")
    def reject_cancel_order_by_admin(
        self, order_id: str, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Approve or reject a customer cancellation request as an admin.

        POST /orders/:id/reject-cancel-by-admin (auth).

        Args:
            order_id: Target order id.
            payload: e.g. {"action": "reject", "reason": "..."}.
        """
        return self._call(
            tool_context,
            "POST",
            f"/orders/{order_id}/reject-cancel-by-admin",
            payload=payload,
        )
