"""Terminal-state signalling tools for transactional specialist agents."""

from typing import Any

from strands import ToolContext, tool

from tools.base import _EcomToolBase


class FlowControlTools(_EcomToolBase):
    """Lets a transactional specialist tell the orchestrator it is finished."""

    @tool(context=True, name="commerce_complete_task")
    def complete_task(
        self, summary: str, tool_context: ToolContext, order_id: str = ""
    ) -> Any:
        """Call this ONLY once the task is fully done (order placed, order
        cancelled, …). Records a terminal COMPLETE status the orchestrator acts on.

        Args:
            summary: One-sentence, user-facing summary of what was done.
            order_id: The order id, when the task produced or acted on one.
        """
        data = self._data(tool_context)
        data["status"] = "COMPLETE"
        data["task_summary"] = summary
        if order_id:
            data["order_id"] = order_id
        tool_context.agent.state.set("data", data)
        self.logger.info(f"[flow] task COMPLETE — {summary}")
        return self.responses.ok(
            {"status": "COMPLETE", "summary": summary, "order_id": order_id or None}
        ).to_dict()

    @tool(context=True, name="commerce_fail_task")
    def fail_task(self, reason: str, tool_context: ToolContext) -> Any:
        """Call this when the task cannot be completed and should not be retried
        automatically. Records a terminal FAILED status.

        Args:
            reason: One-sentence, user-facing reason.
        """
        data = self._data(tool_context)
        data["status"] = "FAILED"
        data["task_summary"] = reason
        tool_context.agent.state.set("data", data)
        self.logger.warning(f"[flow] task FAILED — {reason}")
        return self.responses.ok({"status": "FAILED", "reason": reason}).to_dict()
