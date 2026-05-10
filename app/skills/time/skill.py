from datetime import datetime

from app.skills.response import SkillResponse
from app.skills.base import Skill


class TimeSkill(Skill):

    intent_name = "time"

    def execute(self, intent):

        now = datetime.now()

        return SkillResponse(
            text=f"Сейчас {now.hour}:{now.minute:02d}"
        )