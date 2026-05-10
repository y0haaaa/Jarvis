# app/intents/matcher.py

import json
from rapidfuzz import fuzz
from app.intents.models import Intent


class IntentMatcher:

    def __init__(self, intents_path: str, threshold: float = 0.55):

        self.threshold = threshold

        with open(intents_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.intents = data["intents"]

    def match(self, text: str) -> Intent:

        best_intent = None
        best_score = 0

        for intent in self.intents:
            for example in intent.get("examples", []):

                score = fuzz.token_set_ratio(text, example.lower())

                if score > best_score:
                    best_score = score
                    best_intent = intent

        confidence = best_score / 100.0

        if confidence < self.threshold or best_intent is None:
            return Intent(
                name=None,
                confidence=confidence,
                raw_text=text
            )

        return Intent(
            name=best_intent["name"],
            confidence=confidence,
            raw_text=text
        )