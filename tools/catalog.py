"""Catalogue tools: shops, categories, products, options, cart, banners, and home feed."""

from typing import Any, Dict, Optional

from strands import ToolContext, tool

from tools.base import _EcomToolBase


class ShopTools(_EcomToolBase):
    """Shop registration and search."""

    @tool(context=True, name="ecom_register_shop")
    def register_shop(self, shop: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Register a new shop.

        PUT /shops (auth). Same handler as PUT /shop-add.

        Args:
            shop: Shop registration body.
        """
        return self._call(tool_context, "PUT", "/shops", payload=shop)

    @tool(name="ecom_search_shops")
    def search_shops(self, filters: Optional[Dict[str, Any]] = None) -> Any:
        """Search for shops.

        POST /shops (public).

        Args:
            filters: Search body, e.g. {"search": "...", "location": {...}, "page": 1}.
        """
        return self._call(None, "POST", "/shops", auth=False, payload=filters or {})

    @tool(context=True, name="ecom_update_shop")
    def update_shop(
        self, shop_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a shop.

        POST /shops/:id (auth).

        Args:
            shop_id: Target shop id.
            updates: Partial shop fields to change.
        """
        return self._call(
            tool_context, "POST", f"/shops/{shop_id}", payload=updates
        )


class CategoryTools(_EcomToolBase):
    """Product categories and sub-categories."""

    @tool(context=True, name="ecom_add_category")
    def add_category(self, category: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Create a category.

        PUT /categories (auth).

        Args:
            category: Category body (name, image, position, …).
        """
        return self._call(tool_context, "PUT", "/categories", payload=category)

    @tool(context=True, name="ecom_update_category")
    def update_category(
        self, category_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a category.

        PATCH /categories/:id (auth).

        Args:
            category_id: Target category id.
            updates: Partial category fields.
        """
        return self._call(
            tool_context, "PATCH", f"/categories/{category_id}", payload=updates
        )

    @tool(context=True, name="ecom_delete_category")
    def delete_category(self, category_id: str, tool_context: ToolContext) -> Any:
        """Delete a category.

        DELETE /categories/:id (auth).

        Args:
            category_id: Target category id.
        """
        return self._call(tool_context, "DELETE", f"/categories/{category_id}")

    @tool(name="ecom_search_categories")
    def search_categories(self, filters: Optional[Dict[str, Any]] = None) -> Any:
        """Search / list categories.

        GET /categories (public).

        Args:
            filters: Query params, e.g. {"search": "...", "shopId": "..."}.
        """
        return self._call(None, "GET", "/categories", auth=False, params=filters)

    @tool(name="ecom_search_shop_categories")
    def search_shop_categories(self, filters: Optional[Dict[str, Any]] = None) -> Any:
        """List all categories for a shop context.

        GET /getall/categories (public).

        Args:
            filters: Query params, e.g. {"shopId": "..."}.
        """
        return self._call(None, "GET", "/getall/categories", auth=False, params=filters)

    @tool(context=True, name="ecom_add_sub_category")
    def add_sub_category(
        self, sub_category: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Create a sub-category.

        PUT /sub-categories (auth).

        Args:
            sub_category: Sub-category body (name, categoryId, …).
        """
        return self._call(
            tool_context, "PUT", "/sub-categories", payload=sub_category
        )

    @tool(context=True, name="ecom_update_sub_category")
    def update_sub_category(
        self, sub_category_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a sub-category.

        PATCH /sub-categories/:id (auth).

        Args:
            sub_category_id: Target sub-category id.
            updates: Partial fields.
        """
        return self._call(
            tool_context,
            "PATCH",
            f"/sub-categories/{sub_category_id}",
            payload=updates,
        )

    @tool(context=True, name="ecom_delete_sub_category")
    def delete_sub_category(
        self, sub_category_id: str, tool_context: ToolContext
    ) -> Any:
        """Delete a sub-category.

        DELETE /sub-categories/:id (auth).

        Args:
            sub_category_id: Target sub-category id.
        """
        return self._call(
            tool_context, "DELETE", f"/sub-categories/{sub_category_id}"
        )

    @tool(name="ecom_search_sub_categories")
    def search_sub_categories(self, filters: Optional[Dict[str, Any]] = None) -> Any:
        """Search / list sub-categories.

        GET /sub-categories (public).

        Args:
            filters: Query params, e.g. {"categoryId": "..."}.
        """
        return self._call(None, "GET", "/sub-categories", auth=False, params=filters)

    @tool(name="ecom_search_categories_with_sub")
    def search_categories_with_sub(
        self, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """List categories together with their sub-categories.

        GET /categories-sub-categories (public).

        Args:
            filters: Query params.
        """
        return self._call(
            None, "GET", "/categories-sub-categories", auth=False, params=filters
        )

    @tool(name="ecom_get_sub_categories_by_category")
    def get_sub_categories_by_category(
        self, category_id: str, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Get sub-categories for a given category id.

        GET /sub-categories/:type (public) — ``:type`` is the category id.

        Args:
            category_id: Parent category id.
            filters: Optional query params.
        """
        return self._call(
            None, "GET", f"/sub-categories/{category_id}", auth=False, params=filters
        )


class ProductTools(_EcomToolBase):
    """Product catalogue, product options, and the shopping cart."""

    @tool(context=True, name="ecom_add_product")
    def add_product(self, product: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Create a product.

        PUT /products (auth).

        Args:
            product: Product body (name, price, categoryId, images, …).
        """
        return self._call(tool_context, "PUT", "/products", payload=product)

    @tool(context=True, name="ecom_update_product")
    def update_product(
        self, product_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a product.

        PATCH /products/:id (auth).

        Args:
            product_id: Target product id.
            updates: Partial product fields.
        """
        return self._call(
            tool_context, "PATCH", f"/products/{product_id}", payload=updates
        )

    @tool(context=True, name="ecom_delete_product")
    def delete_product(self, product_id: str, tool_context: ToolContext) -> Any:
        """Delete a product.

        DELETE /products/:id (auth).

        Args:
            product_id: Target product id.
        """
        return self._call(tool_context, "DELETE", f"/products/{product_id}")

    @tool(name="ecom_search_products")
    def search_products(self, filters: Optional[Dict[str, Any]] = None) -> Any:
        """Search / list products.

        POST /products (public).

        Args:
            filters: Search body, e.g.
                {"search": "milk", "categoryId": "...", "shopId": "...",
                 "sort": "price", "page": 1, "limit": 20}.
        """
        return self._call(None, "POST", "/products", auth=False, payload=filters or {})

    @tool(name="ecom_search_products_by_address")
    def search_products_by_address(self, payload: Dict[str, Any]) -> Any:
        """Search products available for a delivery address / location.

        POST /search-products (public).

        Args:
            payload: e.g. {"lat": .., "lng": .., "search": "...", "page": 1}.
        """
        return self._call(
            None, "POST", "/search-products", auth=False, payload=payload
        )

    @tool(name="ecom_get_shop_products")
    def get_shop_products(
        self, shop_id: str, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """List a shop's products.

        GET /shops/:shopId/products (public).

        Args:
            shop_id: Target shop id.
            filters: Optional query params (page, limit, categoryId, …).
        """
        return self._call(
            None, "GET", f"/shops/{shop_id}/products", auth=False, params=filters
        )

    @tool(name="ecom_get_product_details")
    def get_product_details(self, product_id: str) -> Any:
        """Get one product's full details.

        GET /products/:productId (public).

        Args:
            product_id: Target product id.
        """
        return self._call(None, "GET", f"/products/{product_id}", auth=False)

    @tool(context=True, name="ecom_add_product_options")
    def add_product_options(
        self, product_id: str, options: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Add options (variants/add-ons) to a product.

        PUT /products/:productId/options (auth).

        Args:
            product_id: Target product id.
            options: Option body.
        """
        return self._call(
            tool_context,
            "PUT",
            f"/products/{product_id}/options",
            payload=options,
        )

    @tool(name="ecom_get_product_options")
    def get_product_options(self, product_id: str) -> Any:
        """Get a product's options.

        GET /products/:productId/options (public).

        Args:
            product_id: Target product id.
        """
        return self._call(
            None, "GET", f"/products/{product_id}/options", auth=False
        )

    @tool(context=True, name="ecom_update_product_options")
    def update_product_options(
        self,
        product_id: str,
        option_id: str,
        updates: Dict[str, Any],
        tool_context: ToolContext,
    ) -> Any:
        """Update a product option.

        PATCH /products/:productId/options/:id (auth).

        Args:
            product_id: Target product id.
            option_id: Target option id.
            updates: Partial option fields.
        """
        return self._call(
            tool_context,
            "PATCH",
            f"/products/{product_id}/options/{option_id}",
            payload=updates,
        )

    @tool(context=True, name="ecom_delete_product_options")
    def delete_product_options(
        self, product_id: str, option_id: str, tool_context: ToolContext
    ) -> Any:
        """Delete a product option.

        DELETE /products/:productId/options/:id (auth).

        Args:
            product_id: Target product id.
            option_id: Target option id.
        """
        return self._call(
            tool_context,
            "DELETE",
            f"/products/{product_id}/options/{option_id}",
        )

    # -- cart -----------------------------------------------------------

    @tool(context=True, name="ecom_add_to_cart")
    def add_to_cart(self, item: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Add an item to the signed-in user's cart.

        PUT /carts (auth).

        Args:
            item: e.g. {"productId": "...", "quantity": 2, "optionId": "..."}.
        """
        return self._call(tool_context, "PUT", "/carts", payload=item)

    @tool(context=True, name="ecom_remove_from_cart")
    def remove_from_cart(self, cart_item_id: str, tool_context: ToolContext) -> Any:
        """Remove an item from the cart.

        DELETE /carts/:id (auth).

        Args:
            cart_item_id: Cart line-item id.
        """
        return self._call(tool_context, "DELETE", f"/carts/{cart_item_id}")

    @tool(context=True, name="ecom_update_cart")
    def update_cart(
        self, cart_item_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a cart line item (e.g. quantity).

        PATCH /carts/:id (auth).

        Args:
            cart_item_id: Cart line-item id.
            updates: e.g. {"quantity": 3}.
        """
        return self._call(
            tool_context, "PATCH", f"/carts/{cart_item_id}", payload=updates
        )

    @tool(context=True, name="ecom_get_my_cart")
    def get_my_cart(
        self, tool_context: ToolContext, payload: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Get the signed-in user's current cart.

        POST /carts (auth).

        Args:
            payload: Optional body, e.g. {"addressId": "...", "couponCode": "..."}.
        """
        return self._call(tool_context, "POST", "/carts", payload=payload or {})


class BannerTools(_EcomToolBase):
    """Marketing banners."""

    @tool(context=True, name="ecom_add_banner")
    def add_banner(self, banner: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Create a banner.

        PUT /banners (auth).

        Args:
            banner: Banner body (image, position, link, …).
        """
        return self._call(tool_context, "PUT", "/banners", payload=banner)

    @tool(context=True, name="ecom_update_banner")
    def update_banner(
        self, banner_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a banner.

        PATCH /banners/:id (auth).

        Args:
            banner_id: Target banner id.
            updates: Partial banner fields.
        """
        return self._call(
            tool_context, "PATCH", f"/banners/{banner_id}", payload=updates
        )

    @tool(context=True, name="ecom_delete_banner")
    def delete_banner(self, banner_id: str, tool_context: ToolContext) -> Any:
        """Delete a banner.

        DELETE /banners/:id (auth).

        Args:
            banner_id: Target banner id.
        """
        return self._call(tool_context, "DELETE", f"/banners/{banner_id}")

    @tool(name="ecom_search_banners")
    def search_banners(self, filters: Optional[Dict[str, Any]] = None) -> Any:
        """Search / list banners.

        GET /banners (public).

        Args:
            filters: Query params, e.g. {"position": "home_top"}.
        """
        return self._call(None, "GET", "/banners", auth=False, params=filters)

    @tool(name="ecom_get_banner_positions")
    def get_banner_positions(self) -> Any:
        """List the distinct banner positions in use.

        GET /banners-distinct-positions (public).
        """
        return self._call(None, "GET", "/banners-distinct-positions", auth=False)


class HomeFeedTools(_EcomToolBase):
    """Home-feed sections."""

    @tool(context=True, name="ecom_add_home_feed")
    def add_home_feed(self, home_feed: Dict[str, Any], tool_context: ToolContext) -> Any:
        """Create a home-feed section.

        PUT /home-feeds (auth).

        Args:
            home_feed: Home-feed body (title, type, items/query, position, …).
        """
        return self._call(tool_context, "PUT", "/home-feeds", payload=home_feed)

    @tool(context=True, name="ecom_update_home_feed")
    def update_home_feed(
        self, home_feed_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a home-feed section.

        PATCH /home-feeds/:id (auth).

        Args:
            home_feed_id: Target home-feed id.
            updates: Partial fields.
        """
        return self._call(
            tool_context, "PATCH", f"/home-feeds/{home_feed_id}", payload=updates
        )

    @tool(context=True, name="ecom_delete_home_feed")
    def delete_home_feed(self, home_feed_id: str, tool_context: ToolContext) -> Any:
        """Delete a home-feed section.

        DELETE /home-feeds/:id (auth).

        Args:
            home_feed_id: Target home-feed id.
        """
        return self._call(tool_context, "DELETE", f"/home-feeds/{home_feed_id}")

    @tool(name="ecom_search_home_feeds")
    def search_home_feeds(self, filters: Optional[Dict[str, Any]] = None) -> Any:
        """Search / list home-feed sections.

        GET /home-feeds (public).

        Args:
            filters: Query params, e.g. {"lat": .., "lng": ..}.
        """
        return self._call(None, "GET", "/home-feeds", auth=False, params=filters)
