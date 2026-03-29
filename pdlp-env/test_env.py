#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from env.pdlp_env import PDLPEnv
from env.models import Action, Severity, ActionType

env = PDLPEnv('easy')
obs = env.reset()
print("Observation:", obs.content)

# Test step with dummy action
action = Action(
    detected_entities=["email"],
    severity=Severity.LOW,
    action=ActionType.MASK,
    sanitized_output="[EMAIL] masked"
)

next_obs, reward, done, info = env.step(action)
print("Reward:", reward.score)
print("Done:", done)
print("Total score:", env.score)

