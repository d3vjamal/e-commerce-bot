"""Admin/back-office tools: uploads, delivery location groups, and dashboard metrics."""

from typing import Any, Dict, Optional

from strands import ToolContext, tool

from tools.base import _EcomToolBase


class UploadTools(_EcomToolBase):
    """Presigned S3 upload keys and file cleanup."""

    @tool(context=True, name="ecom_get_upload_keys")
    def get_upload_keys(
        self, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Get presigned S3 keys/URLs for uploading files.

        POST /upload-keys (auth).

        Args:
            payload: e.g. {"files": [{"name": "a.jpg", "type": "image/jpeg"}]}.
        """
        return self._call(tool_context, "POST", "/upload-keys", payload=payload)

    @tool(context=True, name="ecom_remove_files")
    def remove_files(
        self, payload: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Remove previously uploaded files.

        PATCH /remove-files (auth).

        Args:
            payload: e.g. {"keys": ["uploads/a.jpg"]}.
        """
        return self._call(tool_context, "PATCH", "/remove-files", payload=payload)


class LocationGroupTools(_EcomToolBase):
    """Delivery location groups."""

    @tool(context=True, name="ecom_add_location_group")
    def add_location_group(
        self, location_group: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Create a location group.

        PUT /location-groups (auth).

        Args:
            location_group: Location-group body (name, polygon/areas, …).
        """
        return self._call(
            tool_context, "PUT", "/location-groups", payload=location_group
        )

    @tool(context=True, name="ecom_update_location_group")
    def update_location_group(
        self, group_id: str, updates: Dict[str, Any], tool_context: ToolContext
    ) -> Any:
        """Update a location group.

        PATCH /location-groups/:id (auth).

        Args:
            group_id: Target location-group id.
            updates: Partial fields.
        """
        return self._call(
            tool_context, "PATCH", f"/location-groups/{group_id}", payload=updates
        )

    @tool(context=True, name="ecom_delete_location_group")
    def delete_location_group(self, group_id: str, tool_context: ToolContext) -> Any:
        """Delete a location group.

        DELETE /location-groups/:id (auth).

        Args:
            group_id: Target location-group id.
        """
        return self._call(
            tool_context, "DELETE", f"/location-groups/{group_id}"
        )

    @tool(name="ecom_search_location_groups")
    def search_location_groups(
        self, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Search / list location groups.

        GET /location-groups (public).

        Args:
            filters: Query params.
        """
        return self._call(None, "GET", "/location-groups", auth=False, params=filters)


class DashboardTools(_EcomToolBase):
    """Admin dashboard aggregates."""

    @tool(context=True, name="ecom_get_dashboard_data")
    def get_dashboard_data(
        self, tool_context: ToolContext, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Get top-level dashboard metrics.

        GET /dashboard-data (auth).

        Args:
            filters: Query params, e.g. {"from": "2026-01-01", "to": "2026-01-31"}.
        """
        return self._call(tool_context, "GET", "/dashboard-data", params=filters)

    @tool(context=True, name="ecom_get_orders_dashboard_data")
    def get_orders_dashboard_data(
        self, tool_context: ToolContext, filters: Optional[Dict[str, Any]] = None
    ) -> Any:
        """Get order-focused dashboard metrics.

        GET /dashboard-data/orders (auth).

        Args:
            filters: Query params.
        """
        return self._call(
            tool_context, "GET", "/dashboard-data/orders", params=filters
        )
