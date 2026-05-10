from app.skills.response import SkillResponse


class IntentRouter:

    def __init__(self, skills: dict):

        self.skills = skills

    def route(self, intent):

        if not intent.name:

            return SkillResponse(
                text="Не понял команду",
                success=False
            )

        skill = self.skills.get(intent.name)

        if not skill:

            return SkillResponse(
                text="Навык не найден",
                success=False
            )

        return skill.execute(intent)