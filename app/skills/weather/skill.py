from app.skills.response import SkillResponse
from app.skills.base import Skill


class WeatherSkill(Skill):

    intent_name = "weather"

    def execute(self, intent):

        location = intent.entities.get("location", "current")

        return SkillResponse(
            text=f"Погода для {location} пока не реализована"
        )