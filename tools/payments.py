"""Payment record, Razorpay gateway, and coupon tools."""

from typing import Any, Dict, Optional

from strands import ToolContext, tool

from tools.base import _EcomToolBase


class PaymentTools(_EcomToolBase):
    """Payment records."""

    @tool(context=True, name="ecom_add_payment")
    def add_payment(self, payment: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Create a payment record.

        PUT /payments (auth).

        Args:
            payment: Payment body.
        """
        return self._call(tool_context, "PUT", "/payments", payload=payment)

    @tool(context=True, name="ecom_update_payment")
    def update_payment(
        self, payment_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a payment record.

        PATCH /payments/:id (auth).

        Args:
            payment_id: Target payment id.
            updates: Partial fields.
        """
        return self._call(
            tool_context, "PATCH", f"/payments/{payment_id}", payload=updates
        )

    @tool(context=True, name="ecom_delete_payment")
    def delete_payment(self, payment_id: str, tool_context: ToolContext) -> Any:
        """Delete a payment record.

        DELETE /payments/:id (auth).

        Args:
            payment_id: Target payment id.
        """
        return self._call(tool_context, "DELETE", f"/payments/{payment_id}")

    @tool(context=True, name="ecom_search_payments")
    def search_payments(
        self, tool_context: ToolContext, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Search / list payment records.

        GET /payments (auth).

        Args:
            filters: Query params.
        """
        return self._call(tool_context, "GET", "/payments", params=filters)


class RazorpayTools(_EcomToolBase):
    """Razorpay payment gateway operations."""

    @tool(context=True, name="ecom_create_razorpay_order")
    def create_razorpay_order(
        self, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Create a Razorpay order for a checkout.

        PUT /razorpay/order (auth).

        Args:
            payload: e.g. {"amount": 49900, "currency": "INR", "orderId": "..."}.
        """
        return self._call(tool_context, "PUT", "/razorpay/order", payload=payload)

    @tool(context=True, name="ecom_verify_razorpay_payment")
    def verify_razorpay_payment(
        self, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Verify a Razorpay payment signature after checkout.

        POST /razorpay/verify-payment-signature (auth).

        Args:
            payload: {"razorpay_order_id": ..., "razorpay_payment_id": ...,
                      "razorpay_signature": ...}.
        """
        return self._call(
            tool_context,
            "POST",
            "/razorpay/verify-payment-signature",
            payload=payload,
        )

    @tool(context=True, name="ecom_capture_razorpay_payment")
    def capture_razorpay_payment(
        self, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Capture an authorised Razorpay payment.

        POST /razorpay/capture-a-payment (auth).

        Args:
            payload: {"paymentId": ..., "amount": ...}.
        """
        return self._call(
            tool_context, "POST", "/razorpay/capture-a-payment", payload=payload
        )


class CouponTools(_EcomToolBase):
    """Discount coupons."""

    @tool(context=True, name="ecom_add_coupon")
    def add_coupon(self, coupon: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Create a coupon.

        PUT /coupons (auth).

        Args:
            coupon: Coupon body (code, type, value, minOrder, expiry, …).
        """
        return self._call(tool_context, "PUT", "/coupons", payload=coupon)

    @tool(context=True, name="ecom_update_coupon")
    def update_coupon(
        self, coupon_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a coupon.

        PATCH /coupons/:id (auth).

        Args:
            coupon_id: Target coupon id.
            updates: Partial fields.
        """
        return self._call(
            tool_context, "PATCH", f"/coupons/{coupon_id}", payload=updates
        )

    @tool(context=True, name="ecom_delete_coupon")
    def delete_coupon(self, coupon_id: str, tool_context: ToolContext) -> Any:
        """Delete a coupon.

        DELETE /coupons/:id (auth).

        Args:
            coupon_id: Target coupon id.
        """
        return self._call(tool_context, "DELETE", f"/coupons/{coupon_id}")

    @tool(context=True, name="ecom_search_coupons")
    def search_coupons(
        self, tool_context: ToolContext, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Search / list coupons.

        GET /coupons (auth).

        Args:
            filters: Query params.
        """
        return self._call(tool_context, "GET", "/coupons", params=filters)

    @tool(context=True, name="ecom_validate_coupon")
    def validate_coupon(
        self, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Validate a coupon code against the current cart/order.

        POST /coupons/validate (auth).

        Args:
            payload: e.g. {"code": "SAVE10", "cartTotal": 500, "items": [...]}.
        """
        return self._call(
            tool_context, "POST", "/coupons/validate", payload=payload
        )
