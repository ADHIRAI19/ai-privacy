import os
from openai import OpenAI
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from env.pdlp_env import PDLPEnv
from env.models import Action, Severity, ActionType

print("🚀 Baseline started...")

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY", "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"),
    base_url=os.getenv("API_BASE_URL", "https://openrouter.ai/api/v1")
)

def run_baseline(difficulty: str, max_steps: int = 5):
    print(f"\n🧪 Running baseline on {difficulty.upper()} task...")
    
    env = PDLPEnv(difficulty)
    obs = env.reset()
    
    total_score = 0.0
    steps = 0
    
    for step in range(max_steps):
        print("Observation:", obs.content[:100])
        
        prompt = f"""Privacy leak detection task.

Content: {obs.content}
Source: {obs.source}

Return JSON action only:
{{
  "detected_entities": ["email", "phone", ...],
  "severity": "low|medium|high|critical",
  "action": "mask|redact|ignore",
  "sanitized_output": "sanitized text..."
}}

Be precise with sanitization patterns."""

        response = client.chat.completions.create(
            model=os.getenv("MODEL_NAME", "openrouter/auto"),
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.0
        )
        
        print("Model Response:", response)
        
        action_data = response.choices[0].message.content
        print("Raw action data:", action_data)
        
        try:
            action = Action.model_validate_json(action_data)
        except Exception as e:
            print("⚠️ Invalid JSON, using fallback action:", e)
            action = Action(
                detected_entities=["unknown"],
                severity="low",
                action="ignore",
                sanitized_output=obs.content
            )
        
        next_obs, reward, done, info = env.step(action)
        print("Score:", reward)
        
        total_score += reward.score
        steps += 1
        
        print(f"  → Score: {reward.score:.3f} | Feedback: {reward.feedback}")
        
        if done:
            break
            
        obs = next_obs
    
    avg_score = total_score / steps
    print(f"✅ {difficulty.upper()} Final: {avg_score:.3f} ({steps} steps)")
    return avg_score

if __name__ == "__main__":
    scores = {}
    for difficulty in ["easy", "medium", "hard"]:
        scores[difficulty] = run_baseline(difficulty)
    
    print(f"\n🎯 Baseline Results: {scores}")

