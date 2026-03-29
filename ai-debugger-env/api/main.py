from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
import uvicorn
import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # Optional
from openai import OpenAI
from ai_debugger_env.env.models import Observation, Action, Reward, Info
from ai_debugger_env.env.environment import DebugEnv
from ai_debugger_env.env.tasks import TASKS

load_dotenv()

app = FastAPI(title="AI Debugger OpenEnv", version="1.0.0")

# Sessions store
sessions: Dict[str, DebugEnv] = {}

class StepRequest(BaseModel):
    session_id: str
    action: Action

class ResetRequest(BaseModel):
    session_id: str
    task_id: Optional[str] = "easy"

class BaselineRequest(BaseModel):
    model: str = "gpt-4o-mini"

@app.post("/reset")
def api_reset(req: ResetRequest):
    if not req.session_id:
        raise HTTPException(status_code=400, detail="session_id required")
    
    try:
        env = DebugEnv(req.task_id)
        obs = env.reset()
        sessions[req.session_id] = env
        return {"observation": obs.model_dump()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/step")
def api_step(req: StepRequest):
    if req.session_id not in sessions:
        raise HTTPException(status_code=400, detail="Session not found. Call /reset first.")
    
    env = sessions[req.session_id]
    try:
        obs, reward, info = env.step(req.action)
        return {
            "observation": obs.model_dump(),
            "reward": reward.model_dump(),
            "info": info.model_dump()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/state/{session_id}")
def api_state(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=400, detail="Session not found.")
    return sessions[session_id].state()

@app.get("/tasks")
def get_tasks():
    return [{"id": k, **v} for k, v in TASKS.items()]

@app.get("/grader/{session_id}")
def get_grader(session_id: str):
    if session_id not in sessions:
        raise HTTPException(status_code=400, detail="Session not found.")
    env = sessions[session_id]
    return {"final_score": env.final_score, "cumulative_reward": env.cumulative_reward}

class OpenAIResponse(BaseModel):
    action: Action

@app.post("/baseline")
def run_baseline(req: BaselineRequest):
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY required")
    
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    results = {}
    
    for task_id in ["easy", "medium", "hard"]:
        session_id = f"baseline_{task_id}"
        # Reset
        env = DebugEnv(task_id)
        obs = env.reset()
        sessions[session_id] = env
        
        total_reward = 0.0
        for step in range(5):  # Max 5 steps per task
            prompt = f"""Task: {env.task['description']}
Code: {obs.buggy_code}
Error: {obs.error_message}
History: {obs.history}
Suggest next action as JSON."""
            
            response = client.chat.completions.create(
                model=req.model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            
            action_json = response.choices[0].message.content
            action = Action.model_validate_json(action_json)
            
            obs, reward, info = env.step(action)
            total_reward += reward.cumulative_reward
            
            if info.done:
                break
        
        results[task_id] = {
            "final_score": env.final_score,
            "total_reward": total_reward,
            "steps": len(env.history)
        }
    
    return results

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
