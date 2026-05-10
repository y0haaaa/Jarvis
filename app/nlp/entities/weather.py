from app.nlp.entities.base import BaseEntityExtractor
from app.intents.models import Intent


class WeatherEntityExtractor(BaseEntityExtractor):

    def extract(self, intent: Intent, text: str) -> dict:

        text = text.lower()

        cleaned = (
            text
            .replace("какая", "")
            .replace("погода", "")
            .strip()
        )

        return {
            "location": cleaned or "current"
        }