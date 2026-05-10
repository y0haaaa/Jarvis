from app.nlp.entities.base import BaseEntityExtractor
from app.intents.models import Intent


class OpenAppEntityExtractor(BaseEntityExtractor):

    def extract(self, intent: Intent, text: str) -> dict:

        text = text.lower()

        cleaned = (
            text
            .replace("открой", "")
            .replace("открыть", "")
            .strip()
        )

        return {
            "app": cleaned
        }