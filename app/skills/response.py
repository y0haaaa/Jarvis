from dataclasses import dataclass, field


@dataclass
class SkillResponse:

    text: str

    success: bool = True

    data: dict = field(default_factory=dict)

    waiting_entity: str | None = None

    next_intent: str | None = None