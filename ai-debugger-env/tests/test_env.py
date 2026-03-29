import pytest
from env.environment import DebugEnv
from env.models import Action
import json

@pytest.fixture
def env():
    return DebugEnv("easy")

def test_reset(env):
    obs = env.reset()
    assert obs.task_id == "easy"
    assert obs.current_step == 0

def test_step(env):
    obs = env.reset()
    action = Action(type="identify_bug", bug_type="syntax")
    obs2, reward, info = env.step(action)
    assert obs2.current_step == 1
    assert reward.step_reward > -1  # Basic reward check
    assert isinstance(info.done, bool)

def test_max_steps(env):
    obs = env.reset()
    for _ in range(11):
        action = Action(type="identify_bug")
        _, _, info = env.step(action)
        if info.done:
            break
    assert info.done == True

def test_grader_easy():
    from env.graders import Grader
    score = Grader.grade_easy(
        {"bug_type": "syntax", "explanation": "missing colon", "fixed_code": "fixed"},
        "easy"
    )
    assert score >= 0.4

if __name__ == "__main__":
    pytest.main([__file__])
