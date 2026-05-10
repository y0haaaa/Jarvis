# app/intents/models.py

from dataclasses import dataclass, field


@dataclass
class Intent:
    name: str | None
    confidence: float
    entities: dict = field(default_factory=dict)
    raw_text: str = ""