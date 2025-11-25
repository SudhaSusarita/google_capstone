# Getting Started with HR Agent System

An intelligent AI-powered HR assistant that evaluates candidate-job fit using a sophisticated multi-agent architecture.

---

## Prerequisites

- **Python 3.11 or higher**
- **Gemini API Key** ([Get one here](https://console.anthropic.com/))

---

## Installation

```bash
# Install dependencies
pip install pydantic-ai pydantic-evals logfire chromadb httpx

# Or install as editable package
uv pip install -e .
```

---

## Quick Start

### 1. Set Up Environment

```bash
# Set API key
export Gemini=$(op read "key_loc")
# Or directly: export ANTHROPIC_API_KEY='your-key'

# Enable observability (optional)
export ENABLE_OTEL=true
```

### 2. Run the Agent

```bash
python3 -m agent.hr_agent
```

### 3. View Observability (Optional)

If you enabled OTEL:
```bash
open http://localhost:5173
```

---

## Usage Examples

### Interactive Chat

```
🤖 Alex: Hi! I'm Alex, your HR assistant. Please provide the CV and JD file paths.

👤 You: I have a CV at /Users/sudhabalaguru/Projects/capstone/trial_data/John_Doe_CV.txt

🤖 Alex: CV validated successfully. Now provide the JD file path.

👤 You: I have a JD at /Users/sudhabalaguru/Projects/capstone/trial_data/JD.txt

🤖 Alex: Both files validated! What would you like to know?

👤 You: What is the fit category?

🤖 Alex: **Best Fit** - 92% match
    • Strong React and Node.js experience
    • Proven AWS expertise
    • Recommendation: Proceed to interview
```

### Programmatic Usage

```python
from agent.hr_agent import hr_assistant
from model.agent_model import HRAgentDeps

deps = HRAgentDeps()
message_history = []

# Upload CV
await hr_assistant.run(
    "I have a CV at /path/to/cv.txt",
    deps=deps,
    message_history=message_history
)

# Upload JD
await hr_assistant.run(
    "I have a JD at /path/to/jd.txt",
    deps=deps,
    message_history=message_history
)

# Analyze
response = await hr_assistant.run(
    "What is the fit category?",
    deps=deps,
    message_history=message_history
)

print(response.data)
```

### Running Evaluations

```bash
# Full evaluation suite
python3 -m evaluations.run_all_evals

# Quick test
python3 -m evaluations.quick_eval

# Baseline comparison
python3 -m evaluations.baseline_comparison
```

---

For more details, see:
- **[README.md](README.md)** - Features, troubleshooting, architecture
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Technical deep-dive
