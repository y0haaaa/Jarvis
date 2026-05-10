# app/intents/processor.py

from app.intents.models import Intent
from app.intents.matcher import IntentMatcher
from app.nlp.normalizer import TextNormalizer
from app.nlp.entity_extractor import EntityExtractor


class IntentProcessor:

    def __init__(self):
        self.normalizer = TextNormalizer()
        self.matcher = IntentMatcher("app/intents/intents.json")
        self.extractor = EntityExtractor()

    def process(self, text: str) -> Intent:

        # 1. normalize
        normalized = self.normalizer.normalize(text)

        # 2. intent
        intent = self.matcher.match(normalized)

        # 3. entities
        intent.entities = self.extractor.extract(intent, text)

        # 4. keep raw text
        intent.raw_text = text

        return intent