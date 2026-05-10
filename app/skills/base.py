from abc import ABC, abstractmethod

from app.skills.response import SkillResponse
from app.intents.models import Intent


class Skill(ABC):

    intent_name: str = ""

    @abstractmethod
    def execute(self, intent: Intent) -> SkillResponse:
        pass