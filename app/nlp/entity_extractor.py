# app/nlp/entity_extractor.py
from app.intents.models import Intent

class EntityExtractor:

    def extract(self, intent: Intent, text: str) -> dict:

        entities = {}
        text = text.lower()

        # TIME
        if intent.name == "time":
            return {}

        # WEATHER
        if intent.name == "weather":
            cleaned = text.replace("какая", "").replace("погода", "").strip()
            entities["location"] = cleaned or "current"

        # SEARCH IMAGES
        elif intent.name == "search_images":
            cleaned = text.replace("найди", "").replace("картинки", "").strip()
            entities["query"] = cleaned

        # OPEN APP
        elif intent.name == "open_app":
            cleaned = text.replace("открой", "").strip()
            entities["app"] = cleaned

        return entities