class IntentRouter:

    def __init__(self, skills):
        self.skills = skills

    def route(self, intent):

        if not intent.name:
            return "Не понял команду"

        skill = self.skills.get(intent.name)

        if not skill:
            return "Нет такого навыка"

        if intent.confidence < 0.4:
            return "Я не уверен что ты это имел в виду"

        return skill.execute(intent)