from datetime import datetime

class TimeSkill:

    intent_name = "time"

    def execute(self, intent):
        now = datetime.now()
        return f"Сейчас {now.hour:02d}:{now.minute:02d}"