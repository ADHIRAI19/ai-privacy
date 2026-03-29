from typing import Dict, Any, Tuple
from pydantic import Field
from .models import Observation, Action, Reward, Info, Severity, ActionType
from .data import EASY_SAMPLES, MEDIUM_SAMPLES, HARD_SAMPLES, SENSITIVE_PATTERNS
import re
import random

class PDLPEnv:
    def __init__(self, task_difficulty: str = "easy"):
        self.task_difficulty = task_difficulty
        self.current_step = 0
        self.total_steps = 2  # 2 samples per episode
        self.samples = self._get_samples()
        self.score = 0.0
        self.history = []

    def _get_samples(self):
        samples_map = {
            "easy": EASY_SAMPLES,
            "medium": MEDIUM_SAMPLES,
            "hard": HARD_SAMPLES
        }
        return random.sample(samples_map[self.task_difficulty], min(2, len(samples_map[self.task_difficulty])))

    def reset(self) -> Observation:
        self.current_step = 0
        self.score = 0.0
        self.history = []
        sample = self.samples[0]
        return Observation(
            content=sample["content"],
            source=sample["source"],
            context="Privacy leak detection task",
            step_id=0
        )

    def step(self, action: Action) -> Tuple[Observation, Reward, bool, Info]:
        sample = self.samples[self.current_step]
        true_entities = sample["entities"]
        true_severity = sample["severity"]
        true_sanitized = sample["sanitized"]
        
        # Simple grader
        score = 0.0
        feedback = []
        
        # Entity detection (0.4) - fuzzy matching + partial credit
        entity_synonyms = {
            'jwt': ['jwt', 'token', 'auth_token', 'bearer'],
            'password': ['password', 'pwd', 'pass'],
            'api_key': ['api_key', 'apikey', 'key']
        }
        detected_matched = 0
        for true_entity in true_entities:
            matched = False
            for detected in action.detected_entities:
                if detected.lower() == true_entity.lower() or any(syn in detected.lower() for syn in entity_synonyms.get(true_entity.lower(), [])):
                    matched = True
                    break
            if matched:
                detected_matched += 1
        detected_correct = detected_matched / len(true_entities) if true_entities else 1.0
        detected_correct = max(0.5, detected_correct)  # Partial credit minimum
        score += 0.4 * detected_correct
        feedback.append(f"Entities: {detected_correct:.2f}")
        
        # Severity (0.2)
        severity_score = 1.0 if action.severity == true_severity else 0.0
        score += 0.2 * severity_score
        feedback.append(f"Severity: {severity_score:.0f}")
        
        # Action (0.2)
        action_score = 1.0 if action.action == ActionType.MASK else 0.5  # MASK is preferred
        score += 0.2 * action_score
        feedback.append(f"Action: {action_score:.1f}")
        
        # Sanitization quality (0.2) - flexible matching
        sanitized_clean = re.sub(r'\\*|\[REDACTED\]|\[MASKED\]|TOKEN_REMOVED', '', action.sanitized_output.lower())
        good_sanitization = any(sensitive_pattern in true_sanitized.lower() for sensitive_pattern in SENSITIVE_PATTERNS) and len(sanitized_clean) > 0
        sanitization_score = 1.0 if good_sanitization else 0.7
        score += 0.2 * sanitization_score
        feedback.append(f"Sanitization: {sanitization_score:.1f}")
        
        # Penalties
        # Reduced API key penalty for fuzzy match
        api_key_matched = any('key' in detected.lower() or 'apikey' in detected.lower() for detected in action.detected_entities)
        if "api_key" in true_entities and not api_key_matched:
            score -= 0.3  # Reduced from 0.5
            feedback.append("Missed API key")
        # Conditional over-masking - only penalize if correct redaction detected
        sanitized_ratio = len(action.sanitized_output) / len(sample["content"])
        if sanitized_ratio < 0.3 and detected_correct > 0.7:  # Only penalize if good detection but excessive removal
            score -= 0.1
            feedback.append("Mild over-masking")
            
        score = max(0.0, min(1.0, score))
        self.score += score
        self.history.append({"step": self.current_step, "score": score})
        
        self.current_step += 1
        done = self.current_step >= self.total_steps
        
        if done:
            next_obs = None
        else:
            sample = self.samples[self.current_step]
            next_obs = Observation(
                content=sample["content"],
                source=sample["source"],
                context="Privacy leak detection task",
                step_id=self.current_step
            )
        
        reward = Reward(score=score, feedback=" | ".join(feedback))
        info = Info(done=done, current_step=self.current_step, total_steps=self.total_steps)
        
        return next_obs, reward, done, info

    def state(self) -> Dict[str, Any]:
        return {
            "task_difficulty": self.task_difficulty,
            "current_step": self.current_step,
            "total_score": self.score,
            "history": self.history
        }

