# app/nlp/entities/timer.py

import re

from app.nlp.entities.base import BaseEntityExtractor
from app.intents.models import Intent


class TimerEntityExtractor(BaseEntityExtractor):

    def extract(self, intent: Intent, text: str) -> dict:

        text = text.lower()

        # ищем:
        # 5 минут
        # 10 секунд
        # 3 мин
        # 20 сек

        match = re.search(
            r"(\d+)\s*(секунд|сек|секунды|минут|минута|минуты|мин)?",
            text
        )

        if not match:
            return {}

        value = int(match.group(1))
        unit_raw = match.group(2)

        # default = minutes
        unit = "minutes"

        if unit_raw:

            if "сек" in unit_raw:
                unit = "seconds"

            elif "мин" in unit_raw:
                unit = "minutes"

        return {
            "duration": value,
            "unit": unit
        }