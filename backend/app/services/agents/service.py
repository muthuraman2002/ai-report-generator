from uuid import uuid4
from app.services.security.prompt_guard import PromptGuard


class AgentService:
    allowed_tools = [
        "rag_search",
        "generate_aggregation",
        "validate_aggregation",
        "run_safe_aggregation",
        "summarize_report",
        "schedule_report",
    ]

    def __init__(self, guard: PromptGuard) -> None:
        self.guard = guard

    async def plan(self, goal: str) -> dict:
        cleaned = self.guard.validate_user_text(goal)
        return {
            "workflow_id": str(uuid4()),
            "status": "planned",
            "steps": [
                {"name": "validate_goal", "status": "completed"},
                {"name": "retrieve_context", "tool": "rag_search", "status": "pending"},
                {"name": "generate_safe_report", "tool": "generate_aggregation", "status": "pending"},
                {"name": "verify_output", "tool": "validate_aggregation", "status": "pending"},
            ],
            "goal": cleaned,
            "allowed_tools": self.allowed_tools,
        }
