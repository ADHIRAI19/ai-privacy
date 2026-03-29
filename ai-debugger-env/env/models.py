from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum

class ActionType(str, Enum):
    IDENTIFY_BUG = "identify_bug"
    LOCATE_LINE = "locate_line"
    SUGGEST_FIX = "suggest_fix"
    REWRITE_CODE = "rewrite_code"
    RUN_TEST = "run_test"

class Action(BaseModel):
    type: ActionType = Field(..., description="Type of action")
    bug_type: Optional[str] = Field(None, description="Identified bug type e.g. 'syntax', 'logical'")
    line_number: Optional[int] = Field(None, description="Line number of bug")
    explanation: Optional[str] = Field(None, description="Reasoning for the action")
    fixed_code: Optional[str] = Field(None, description="Rewritten corrected code")
    test_result: Optional[str] = Field(None, description="Test execution result")

class Observation(BaseModel):
    task_id: str = Field(..., description="Task identifier: 'easy', 'medium', 'hard'")
    buggy_code: str = Field(..., description="Buggy code snippet")
    error_message: str = Field(..., description="Error or expected vs actual")
    expected_output: Optional[str] = Field(None, description="Expected output for hard tasks")
    history: List[Dict[str, Any]] = Field(default_factory=list, description="Previous actions and observations")
    current_step: int = Field(0, description="Current step count")

class Reward(BaseModel):
    step_reward: float = Field(0.0, description="Reward for this step")
    cumulative_reward: float = Field(0.0, description="Total reward so far")
    task_score: Optional[float] = Field(None, description="Final task score 0.0-1.0")

class Info(BaseModel):
    done: bool = Field(False)
    task_description: str = Field("")
    max_steps: int = 10
