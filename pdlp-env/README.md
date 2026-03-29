# 🛡️ PDLP Environment
## Privacy & Data Leak Prevention RL Environment

### 🎯 Problem
AI systems ingest massive logs containing PII, API keys, JWTs, passwords. Current rule-based sanitization fails on obfuscated/obscure leaks. **RL agents can learn robust detection + context-aware sanitization.**

### 🔧 Solution
Pure Python OpenAI Gym environment training AI agents to:
1. **Detect** 5 PII types (email, phone, JWT, API key, password)
2. **Classify** severity (low/medium/high/critical)
3. **Act** (mask/redact/ignore)
4. **Sanitize** without breaking context

### 📊 Tasks (Increasing Difficulty)
| Task | Examples | Entities | Baseline |
|------|----------|----------|----------|
| **EASY** | `support@company.com`, `555-123-4567` | email, phone | **0.85** |
| **MEDIUM** | masked cards, `newpass123!@#` | credit_card, password | **0.80** |
| **HARD** | `eyJhbGciOiJIUzI1NiIs...`, `db_password=supersecret123` | JWT/token, conn strings | **0.77** |

### 🎮 Action Space
```python
Action(
  detected_entities: ["jwt", "password"],  # Multi-label
  severity: "low|medium|high|critical",
  action: "mask|redact|ignore",
  sanitized_output: str  # Preserves context
)
```

### 👁️ Observation Space
```
content: str  # Raw log line
source: str    # "http_header", "auth_log", "debug_log"  
context: str   # "Privacy leak detection task"
step_id: int
```

### ⚖️ Reward Engineering (Sophisticated)
```
Base (0.4): Entity detection F1 (fuzzy JWT/key matching, min 0.5 partial credit)
+ Severity match (0.2)
+ Preferred action MASK (0.2 vs 0.1 redact)
+ Sanitization quality (0.2)
- Missed API key (-0.3)
- Conditional over-masking (-0.1)
---
Range: 0.0 → 1.0 per step
```

### 🚀 Quick Start
```bash
pip install -r requirements.txt
MODEL_NAME=google/gemini-2.5-flash-lite python baseline/run_baseline.py
```

**Expected:**
```
EASY: 0.85 | MEDIUM: 0.80 | HARD: 0.77
```

### 🏗️ Architecture
```
pdlp-env/
├── env/           # Gym environment + grader
│   ├── pdlp_env.py
│   ├── models.py  # Pydantic schemas
│   └── data.py    # 10+ curated samples
├── baseline/      # OpenRouter DeepSeek baseline
├── openenv.yaml   # OpenEnv compatible
└── requirements.txt
```

### 🎖️ Production Ready
- ✅ Pure Python (Python 3.13+)
- ✅ OpenEnv compatible (`openenv validate openenv.yaml`)
- ✅ HF Spaces ready
- ✅ Env vars (API_KEY, MODEL_NAME)
- ✅ Robust JSON fallback
- ✅ Rate limit resilient

### 📈 Leaderboard Potential
Current baseline (Gemini Flash): **E=0.85/M=0.80/H=0.77**
SOTA agents can reach **0.95+** via:
1. Multi-step reasoning
2. Context learning
3. Ensemble detection

---

**Stop AI data leaks. Train safer models. 🛡️**

