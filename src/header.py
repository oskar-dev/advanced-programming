import json
import uuid
from enum import Enum, StrEnum

# globals
RABBIT_QUEUE_IMAGES_TO_SCAN = "images_to_scan"

# types


class Status(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    ERROR = "error"


class Type(Enum):
    FILE = 1 << 0
    URL = 1 << 1
    UPLOAD = 1 << 2


class DetectionRequest:
    def __init__(self, type: Type, payload) -> None:
        self.id = uuid.uuid4()
        self.status = Status.PENDING
        self.type = type
        self.payload = payload

    def to_dict(self):
        return {
            "id": str(self.id),
            "status": self.status.value,
            "type": self.type.value,
            "payload": self.payload,
        }
