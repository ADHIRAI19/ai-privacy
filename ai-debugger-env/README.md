# AI Debugger OpenEnv 🐛🔧

Production-grade OpenEnv for training AI agents to debug code. Simulates real developer workflows with syntax, logical, and complex bugs.

## 🚀 Quick Start

```bash
cd ai-debugger-env
pip install -r requirements.txt
openenv validate openenv.yaml  # Should pass
uvicorn api.main:app --reload  # API at http://localhost:8000
```

## 📋 API Endpoints

- `POST /reset {session_id, task_id}` → Observation
- `POST /step {session_id, action}` → Obs, Reward, Info  
- `GET /state/{session_id}` → Full state
- `GET /tasks` → List tasks
- `POST /baseline {model}` → Run OpenAI baseline
- `GET /grader/{session_id}` → Final score

**Example:**
```bash
curl -X POST http://localhost:8000/reset -d '{"session_id":"test","task_id":"easy"}'
curl -X POST http://localhost:8000/step -d '{"session_id":"test","action":{"type":"identify_bug","bug_type":"syntax"}}'
```

## 🎯 Tasks

1. **Easy**: Syntax error (missing colon) → Score via string match
2. **Medium**: Off-by-one loop → Partial reasoning + fix check
3. **Hard**: Recursion bug → Unit test execution

## 💰 Reward Design (Dense)

```
+1.0: Correct bug_type match
+0.5: Quality explanation  
+1.0: Plausible fixed_code
+2.0 * final_score: Completion bonus
-0.2: Per step penalty
-1.0: Invalid sequencing
```

Range: [-2.0, 5.0]

## 📊 Baseline Results (gpt-4o-mini)

Expected ~0.8+ avg score across 3 tasks.

```bash
OPENAI_API_KEY=sk-... python baseline/baseline.py
```

## 🐳 Docker

```bash
docker build -t ai-debugger-env .
docker run -p 8000:8000 -e OPENAI_API_KEY=sk-... ai-debugger-env
```

## 🧪 Testing

```bash
pip install pytest
pytest tests/
```

## Real-World Motivation

Teaches agents production debugging skills used daily by 10M+ developers. Scalable to 100+ bug types.

## Action Space

```json
{"type": "identify_bug", "bug_type": "syntax", "explanation": "..."}
{"type": "rewrite_code", "fixed_code": "..."}
```

## Observation Space

Includes code, error, step history.

---

✅ **Fully deterministic** | ✅ **OpenEnv validated** | ✅ **Deploy ready**
