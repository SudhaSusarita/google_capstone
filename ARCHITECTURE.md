# HR Agent System Architecture

Technical overview of the multi-agent HR assistant system.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         USER                                 │
│                    (Interactive CLI)                         │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                      HR AGENT                                │
│              (Coordinator & Orchestrator)                    │
│                                                              │
│  Tools: validate_files, analyze_candidate,                  │
│         save_to_memory, search_candidates                   │
└──────┬──────────────────────────────────────────┬───────────┘
       │                                          │
       │                                          │
   ┌───▼────────┐                            ┌───▼────────┐
   │  SERVICES  │                            │   AGENTS   │
   │            │                            │            │
   │ • File Val │                            │ • Scorer   │
   │ • PII      │                            │ • CV Anal  │
   │ • Memory   │                            │ • JD Anal  │
   └────┬───────┘                            └─────┬──────┘
        │                                          │
        │         ┌────────────────────────────────┘
        │         │
        ▼         ▼
┌─────────────────────────────────────────────────────────────┐
│                    STORAGE LAYER                             │
│                                                              │
│  • ChromaDB (Vector Database) - Persistent Memory           │
│  • File System - Validated CV/JD Files                      │
│  • RAM - Session State & Message History                    │
└─────────────────────────────────────────────────────────────┘
```

---

## Agent Orchestration

### Agent Hierarchy

```
┌─────────────────────────────────────────────┐
│          HR AGENT (Level 1)                 │
│          Main Coordinator                   │
│                                             │
│  Manages: Conversation, Files, Memory       │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│        SCORER AGENT (Level 2)               │
│          Analysis Orchestrator              │
│                                             │
│  Combines: CV + JD → Scoring Report         │
└──────────┬───────────────┬──────────────────┘
           │               │
           ▼               ▼
┌──────────────────┐  ┌──────────────────┐
│   CV ANALYSER    │  │   JD ANALYSER    │
│    (Level 3)     │  │    (Level 3)     │
│                  │  │                  │
│ Extracts skills, │  │ Extracts must-   │
│ experience,      │  │ have/nice-to-    │
│ learning curve   │  │ have skills      │
└──────────────────┘  └──────────────────┘
```

### Orchestration Flow

```
User Query
    ↓
HR Agent (validates intent)
    ↓
    ├─→ File Validation Service
    ├─→ PII Guardrail Service
    └─→ Scorer Agent
            ↓
            ├──→ CV Analyser (parallel)
            │       ↓
            │    CV JSON
            │
            └──→ JD Analyser (parallel)
                    ↓
                 JD JSON
                    ↓
            Scorer combines both
                    ↓
            Scoring Report (JSON)
                    ↓
HR Agent (natural language response)
    ↓
User receives answer
```

---

## Data Flow

```
User Input
    ↓
PII Guardrail → HR Agent
    ↓
File Validation / Scorer / Memory / Search
    ↓
Response to User
```

---

## Memory Management

### Three-Layer Architecture

```
┌─────────────────────────────────────────────────────────┐
│  LAYER 1: SESSION MEMORY                                │
│  ┌───────────────────────────────────────────────────┐  │
│  │  message_history: list[dict]                      │  │
│  │  Storage: RAM                                     │  │
│  │  Lifetime: Current chat session                   │  │
│  │  Purpose: Conversation context                    │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  LAYER 2: STATE MEMORY                                  │
│  ┌───────────────────────────────────────────────────┐  │
│  │  HRAgentDeps                                      │  │
│  │  • has_cv, has_jd (flags)                        │  │
│  │  • cv_path, jd_path                              │  │
│  │  • scoring_result                                │  │
│  │  Storage: RAM                                     │  │
│  │  Lifetime: Current chat session                   │  │
│  │  Purpose: Track workflow progress                 │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────┐
│  LAYER 3: PERSISTENT MEMORY                             │
│  ┌───────────────────────────────────────────────────┐  │
│  │  ChromaDB Vector Database                         │  │
│  │  • Documents: Full evaluations                    │  │
│  │  • Embeddings: Auto-generated vectors            │  │
│  │  • Metadata: Name, fit, match %, timestamp       │  │
│  │  Storage: Disk (storage/chroma_db/)              │  │
│  │  Lifetime: Permanent (survives restart)           │  │
│  │  Purpose: Semantic search                         │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

## PII Management

### Protection Strategy

```
User Input
    ↓
┌─────────────────────────────────┐
│   PII GUARDRAIL SERVICE         │
│                                 │
│   Detects & Redacts:           │
│   • Email → [EMAIL]            │
│   • Phone → [PHONE]            │
│   • SSN → [SSN]                │
│   • Credit Card → [CREDIT_CARD]│
│   • IP → [IP]                  │
│   • ZIP → [ZIP]                │
│   • DOB → [DOB]                │
└─────────────────────────────────┘
    ↓
Redacted Input → HR Agent
```

### What's Protected vs Not Protected

```
✓ PROTECTED (Redacted)
├─ User chat input
├─ Conversational messages
└─ Stored in message_history

✗ NOT PROTECTED (Original)
├─ CV files (needed for analysis)
├─ JD files (needed for analysis)
└─ ChromaDB storage (evaluation data)
```

---

## Evaluation Framework

### Test Architecture

```
┌────────────────────────────────────────────┐
│         PYDANTIC EVALS FRAMEWORK           │
├────────────────────────────────────────────┤
│                                            │
│  Test Case → HR Agent → Response          │
│      ↓                                     │
│  LLM Judge (0.0-1.0 score)                │
│      ↓                                     │
│  Pass/Fail Report                          │
└────────────────────────────────────────────┘

3 Test Types:
├─ Pydantic Evals (7 cases, LLM judge)
├─ Baseline Comparison (multi vs single agent)
└─ Quick Eval (keyword validation)
```

### Performance Comparison

```
Multi-Agent System
┌──────────────────────────────────┐
│ Completeness:      100%          │
│ Response Detail:   1847 chars    │
│ Components:        5/5           │
└──────────────────────────────────┘

vs

Single-Agent System
┌──────────────────────────────────┐
│ Completeness:      60%           │
│ Response Detail:   892 chars     │
│ Components:        3/5           │
└──────────────────────────────────┘

Improvements: +66.7% completeness, +107% detail
```

---

## Technology Stack

```
┌─────────────────────────────────────────┐
│  USER INTERFACE                         │
│  • CLI (interactive.py)                 │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│  AGENT LAYER                            │
│  • Pydantic AI Framework                │
│  • Claude Sonnet 4 (LLM)                │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│  SERVICES LAYER                         │
│  • File Validation (Pydantic)           │
│  • PII Guardrails (Regex)               │
│  • Memory Service (ChromaDB)            │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│  STORAGE LAYER                          │
│  • ChromaDB (Vector DB)                 │
│  • File System (CV/JD storage)          │
│  • Logfire (OTEL Observability)         │
└─────────────────────────────────────────┘
```

---

## Key Design Decisions

**Why Multi-Agent?**
- Specialized expertise per domain
- Parallel processing (CV + JD simultaneously)
- Better error isolation
- Modular, testable components

**Why ChromaDB?**
- Semantic search capabilities
- Auto-generated embeddings
- Persistent storage
- No external dependencies

**Why Three-Layer Memory?**
- Session memory: Fast conversation context
- State memory: Workflow tracking
- Persistent memory: Long-term retrieval

**Why PII Guardrails on Input Only?**
- Protect user privacy in chat
- Preserve candidate data integrity for analysis
- Balance security with functionality
