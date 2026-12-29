"""Shopper account tools (wishlists)."""

from typing import Any, Dict, Optional

from strands import ToolContext, tool

from tools.base import _EcomToolBase


class WishlistTools(_EcomToolBase):
    """Wishlists and their items."""

    @tool(context=True, name="ecom_add_wishlist")
    def add_wishlist(self, wishlist: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Create a wishlist.

        PUT /wishlists (auth).

        Args:
            wishlist: Wishlist body (name, …).
        """
        return self._call(tool_context, "PUT", "/wishlists", payload=wishlist)

    @tool(context=True, name="ecom_update_wishlist")
    def update_wishlist(
        self, wishlist_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a wishlist.

        PATCH /wishlists/:id (auth).

        Args:
            wishlist_id: Target wishlist id.
            updates: Partial fields.
        """
        return self._call(
            tool_context, "PATCH", f"/wishlists/{wishlist_id}", payload=updates
        )

    @tool(context=True, name="ecom_delete_wishlist")
    def delete_wishlist(self, wishlist_id: str, tool_context: ToolContext) -> Any:
        """Delete a wishlist.

        DELETE /wishlists/:id (auth).

        Args:
            wishlist_id: Target wishlist id.
        """
        return self._call(tool_context, "DELETE", f"/wishlists/{wishlist_id}")

    @tool(context=True, name="ecom_search_wishlists")
    def search_wishlists(
        self, tool_context: ToolContext, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Search / list wishlists.

        GET /wishlists (auth).

        Args:
            filters: Query params.
        """
        return self._call(tool_context, "GET", "/wishlists", params=filters)

    @tool(context=True, name="ecom_get_my_wishlist")
    def get_my_wishlist(self, user_id: str, tool_context: ToolContext) -> Any:
        """Get a user's wishlist(s).

        GET /my-wishlists/:userId (auth).

        Args:
            user_id: Target user id.
        """
        return self._call(tool_context, "GET", f"/my-wishlists/{user_id}")

    @tool(context=True, name="ecom_add_to_wishlist")
    def add_to_wishlist(
        self, wishlist_id: str, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Add a product to a wishlist.

        PATCH /wishlists/add/:id (auth).

        Args:
            wishlist_id: Target wishlist id.
            payload: e.g. {"productId": "..."}.
        """
        return self._call(
            tool_context, "PATCH", f"/wishlists/add/{wishlist_id}", payload=payload
        )

    @tool(context=True, name="ecom_remove_from_wishlist")
    def remove_from_wishlist(
        self, wishlist_id: str, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Remove a product from a wishlist.

        PATCH /wishlists/remove/:id (auth).

        Args:
            wishlist_id: Target wishlist id.
            payload: e.g. {"productId": "..."}.
        """
        return self._call(
            tool_context,
            "PATCH",
            f"/wishlists/remove/{wishlist_id}",
            payload=payload,
        )
