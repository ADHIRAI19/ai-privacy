from typing import Tuple, Dict, Any
from .models import Observation, Action, Reward, Info
from .tasks import get_task
from .graders import Grader

class DebugEnv:
    def __init__(self, task_id: str = "easy"):
        self.task_id = task_id
        self.task = get_task(task_id)
        self.current_step = 0
        self.max_steps = 10
        self.history: list[Dict[str, Any]] = []
        self.done = False
        self.cumulative_reward = 0.0
        self.final_score = None
        self.grader = Grader.get_grader(task_id)

    def reset(self) -> Observation:
        """Reset environment to initial state."""
        self.current_step = 0
        self.history = []
        self.done = False
        self.cumulative_reward = 0.0
        self.final_score = None
        
        obs = Observation(
            task_id=self.task_id,
            buggy_code=self.task["buggy_code"],
            error_message=self.task["error_message"],
            expected_output=self.task.get("expected_output"),
            history=self.history,
            current_step=self.current_step
        )
        return obs

    def step(self, action: Action) -> Tuple[Observation, Reward, Info]:
        """Execute action and return next state."""
        if self.done:
            raise ValueError("Episode finished. Call reset().")

        self.current_step += 1
        action_dict = action.model_dump()
        self.history.append({"step": self.current_step, "action": action_dict})

        # Dense reward calculation
        step_reward = self._compute_step_reward(action_dict)
        self.cumulative_reward += step_reward

        # Check if final action (rewrite_code or run_test)
        is_final_action = action.type in ["REWRITE_CODE", "RUN_TEST"]
        if is_final_action:
            self.final_score = self.grader(action_dict, self.task_id)
            step_reward += self.final_score * 2  # Bonus for completion
            self.done = True

        # Penalize long episodes
        step_reward -= 0.2

        # Update observation
        obs = Observation(
            task_id=self.task_id,
            buggy_code=self.task["buggy_code"],
            error_message=self.task["error_message"],
            expected_output=self.task.get("expected_output"),
            history=self.history,
            current_step=self.current_step
        )

        reward = Reward(
            step_reward=step_reward,
            cumulative_reward=self.cumulative_reward,
            task_score=self.final_score
        )

        info = Info(
            done=self.done,
            task_description=self.task["description"],
            max_steps=self.max_steps
        )

        if self.current_step >= self.max_steps:
            self.done = True

        return obs, reward, info

    def state(self) -> Dict[str, Any]:
        """Return full internal state."""
        return {
            "task_id": self.task_id,
            "current_step": self.current_step,
            "done": self.done,
            "cumulative_reward": self.cumulative_reward,
            "final_score": self.final_score,
            "history": self.history,
            "task": self.task
        }

    def _compute_step_reward(self, action: Dict[str, Any]) -> float:
        """Compute dense reward for action."""
        reward = 0.0
        
        # Bug identification reward
        expected_bug = self.task["bug_type"]
        if action.get("bug_type") == expected_bug:
            reward += 1.0
        
        # Reasoning quality (heuristic)
        explanation = action.get("explanation", "")
        if len(explanation) > 20 and any(word in explanation.lower() for word in ["error", "bug", expected_bug]):
            reward += 0.5
        
        # Fix quality
        if "fixed_code" in action:
            fixed = action["fixed_code"]
            buggy = self.task["buggy_code"]
            if len(fixed) > len(buggy) * 0.8 and not "error" in fixed.lower():  # Basic heuristic
                reward += 1.0
        
        # Penalty for invalid actions
        if action["type"] == "RUN_TEST" and not any(a["type"] == "REWRITE_CODE" for a in self.history):
            reward -= 1.0
        
        return reward
