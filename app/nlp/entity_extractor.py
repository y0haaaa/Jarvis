# app/nlp/entity_extractor.py

from app.intents.models import Intent

from app.nlp.entities.weather import WeatherEntityExtractor
from app.nlp.entities.search import SearchEntityExtractor
from app.nlp.entities.open_app import OpenAppEntityExtractor
from app.nlp.entities.gesture import GestureEntityExtractor
from app.nlp.entities.timer import TimerEntityExtractor

class EntityExtractor:

    def __init__(self):

        self.registry = {
            "weather": WeatherEntityExtractor(),
            "search_images": SearchEntityExtractor(),
            "open_app": OpenAppEntityExtractor(),
            "gesture": GestureEntityExtractor(),
            "timer": TimerEntityExtractor(),
        }

    def extract(self, intent: Intent, text: str) -> dict:

        if not intent or not intent.name:
            return {}

        extractor = self.registry.get(intent.name)

        if not extractor:
            return {}

        return extractor.extract(intent, text)