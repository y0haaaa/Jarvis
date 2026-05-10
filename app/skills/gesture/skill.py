# app/skills/gesture/skill.py

from app.skills.base import Skill
from app.skills.response import SkillResponse
from app.skills.gesture.controller import GestureController


class GestureSkill(Skill):

    def __init__(self):
        self.controller = GestureController()

    intent_name = "gesture"

    def execute(self, intent):

        action = intent.entities.get("action")

        if action == "on":
            self.controller.start()
            return SkillResponse(text="Жестовое управление включено")

        if action == "off":
            self.controller.stop()
            return SkillResponse(text="Жестовое управление выключено")

        return SkillResponse(text="Не понял команду жестов")