"""Base skill class."""
from abc import ABC, abstractmethod


class Skill(ABC):
    """Base class for all NEXUS skills."""

    name: str = "base"
    description: str = "Base skill"
    triggers: list[str] = []

    def __init__(self, agent=None):
        self.agent = agent

    @abstractmethod
    def execute(self, **kwargs) -> dict:
        """Execute the skill. Returns result dict."""
        pass

    def can_handle(self, message: str) -> bool:
        """Check if this skill can handle the message."""
        msg_lower = message.lower()
        return any(t in msg_lower for t in self.triggers)
