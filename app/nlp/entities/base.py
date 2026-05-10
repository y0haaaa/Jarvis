# app/nlp/entities/base.py

from abc import ABC, abstractmethod
from app.intents.models import Intent


class BaseEntityExtractor(ABC):

    @abstractmethod
    def extract(self, intent: Intent, text: str) -> dict:
        pass