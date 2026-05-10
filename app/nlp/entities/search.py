# app/nlp/entities/search_images.py

from app.nlp.entities.base import BaseEntityExtractor
from app.intents.models import Intent


class SearchEntityExtractor(BaseEntityExtractor):

    def extract(self, intent: Intent, text: str) -> dict:

        text = text.lower()

        cleaned = (
            text
            .replace("найди", "")
            .replace("покажи", "")
            .strip()
        )

        return {
            "query": cleaned
        }