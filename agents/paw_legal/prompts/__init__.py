"""PawLegal system prompts for agents."""

try:
    from .prosecutor import PROSECUTOR_SYSTEM_PROMPT
    from .defense import DEFENSE_ATTORNEY_SYSTEM_PROMPT
    from .judge import JUDGE_SYSTEM_PROMPT
    from .orchestrator import ORCHESTRATOR_SYSTEM_PROMPT
except ImportError:
    from prosecutor import PROSECUTOR_SYSTEM_PROMPT
    from defense import DEFENSE_ATTORNEY_SYSTEM_PROMPT
    from judge import JUDGE_SYSTEM_PROMPT
    from orchestrator import ORCHESTRATOR_SYSTEM_PROMPT

__all__ = [
    "PROSECUTOR_SYSTEM_PROMPT",
    "DEFENSE_ATTORNEY_SYSTEM_PROMPT",
    "JUDGE_SYSTEM_PROMPT",
    "ORCHESTRATOR_SYSTEM_PROMPT",
]
