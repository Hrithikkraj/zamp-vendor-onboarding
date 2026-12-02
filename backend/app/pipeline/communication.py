from ..rules.findings import CheckResult, StageResult
from .messages import build_messages


def communication(state, _ctx):
    state.messages = build_messages(state)
    checks = [
        CheckResult(
            f"{message.audience}_message",
            True,
            f"Drafted {message.audience} message: {message.subject}",
        )
        for message in state.messages
    ]
    return StageResult("communication", "passed", checks, [])
