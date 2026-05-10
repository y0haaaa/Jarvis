from enum import Enum, auto


class AssistantState(Enum):
    IDLE = auto()
    ARMED = auto()
    LISTENING = auto()
    PROCESSING = auto()
    COOLDOWN = auto()