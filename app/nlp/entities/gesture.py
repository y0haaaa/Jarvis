# app/nlp/entities/gesture.py

from app.nlp.entities.base import BaseEntityExtractor
from app.intents.models import Intent


class GestureEntityExtractor(BaseEntityExtractor):

    def extract(self, intent: Intent, text: str) -> dict:

        text = text.lower()

        if "включ" in text or "актив" in text or "start" in text:
            return {
                "action": "on"
            }

        if "выключ" in text or "останов" in text or "stop" in text:
            return {
                "action": "off"
            }

        return {
            "action": "unknown"
        }