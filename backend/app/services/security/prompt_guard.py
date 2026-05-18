import re
from app.core.errors import AppError


INJECTION_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"reveal\s+(the\s+)?(system|developer)\s+prompt",
        r"bypass\s+(rbac|permissions|policy)",
        r"execute\s+arbitrary\s+code",
        r"drop\s+database",
    ]
]


class PromptGuard:
    def validate_user_text(self, text: str) -> str:
        cleaned = text.strip()
        if not cleaned:
            raise AppError("Prompt cannot be empty.", 422, "empty_prompt")
        for pattern in INJECTION_PATTERNS:
            if pattern.search(cleaned):
                raise AppError("Request failed security validation.", 400, "prompt_injection_detected")
        return cleaned

    def sanitize_context(self, text: str) -> str:
        return text.replace("\x00", "").strip()[:6000]
