#!/usr/bin/env python3
"""
Baseline inference script for AI Debugger OpenEnv.
Requires OPENAI_API_KEY env var.
"""

import os
import requests
import json
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

API_BASE = "http://localhost:8000"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("Set OPENAI_API_KEY")

from openai import OpenAI
client = OpenAI(api_key=OPENAI_API_KEY)

def run_baseline(model="gpt-4o-mini"):
    results = {}
    
    # POST to /baseline
    response = requests.post(f"{API_BASE}/baseline", json={"model": model})
    
    if response.status_code == 200:
        results = response.json()
    else:
        print(f"Baseline API failed: {response.text}")
        return
    
    print("Baseline Results:")
    print(json.dumps(results, indent=2))
    
    # Compute average score
    avg_score = sum(r["final_score"] for r in results.values()) / len(results)
    print(f"Average Score: {avg_score:.3f}")

def manual_episode(task_id="easy"):
    session_id = f"manual_{task_id}"
    
    # Reset
    resp = requests.post(f"{API_BASE}/reset", json={"session_id": session_id, "task_id": task_id})
    obs = resp.json()["observation"]
    print("Initial Obs:", json.dumps(obs, indent=2))
    
    # Example actions
    actions = [
        {"type": "identify_bug", "bug_type": "syntax", "explanation": "Missing colon in f-string."},
        {"type": "rewrite_code", "fixed_code": obs["buggy_code"].replace("{name}", "{{name}}")}
    ]
    
    for i, act in enumerate(actions):
        step_resp = requests.post(f"{API_BASE}/step", json={"session_id": session_id, "action": act})
        result = step_resp.json()
        print(f"Step {i+1}:", result)
    
    # State and score
    state = requests.get(f"{API_BASE}/state/{session_id}").json()
    print("Final State:", state)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "manual":
        manual_episode("hard")
    else:
        run_baseline()
