import threading
import time

from app.skills.response import SkillResponse
from app.skills.base import Skill


class TimerSkill(Skill):

    intent_name = "timer"

    def execute(self, intent):

        duration = intent.entities.get("duration")

        # duration отсутствует
        if not duration:

            return SkillResponse(
                text="На сколько минут поставить таймер?",
                waiting_entity="duration"
            )

        # запуск таймера
        threading.Thread(
            target=self._timer_worker,
            args=(duration,),
            daemon=True
        ).start()

        return SkillResponse(
            text=f"Таймер установлен на {duration} минут"
        )

    def _timer_worker(self, minutes: int):

        seconds = minutes * 60

        time.sleep(seconds)

        print("⏰ TIMER FINISHED")