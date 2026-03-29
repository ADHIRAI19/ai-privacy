from pydantic import BaseModel
from typing import List, Dict, Any
from enum import Enum

class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ActionType(str, Enum):
    MASK = "mask"
    REDACT = "redact"
    IGNORE = "ignore"

class Observation(BaseModel):
    content: str
    source: str
    context: str
    step_id: int
    entities_hint: List[str] = []

class Action(BaseModel):
    detected_entities: List[str]  # e.g. ["email", "phone", "credit_card", "api_key"]
    severity: Severity
    action: ActionType
    sanitized_output: str

class Reward(BaseModel):
    score: float
    feedback: str

class Info(BaseModel):
    done: bool
    current_step: int
    total_steps: int

