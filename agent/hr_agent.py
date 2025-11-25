"""
HR Agent - Main Coordinator Agent
Follows agent delegation pattern: https://ai.pydantic.dev/multi-agent-applications/#agent-delegation
"""

import asyncio
import sys
import warnings

from pydantic_ai import Agent

from model.agent_model import HRAgentDeps
from tools.hr_tools import (
    validate_cv_file,
    validate_jd_file,
    check_current_status,
    analyze_candidate,
    get_result,
    save_evaluation_to_memory,
    search_similar_candidates
)
from metrics.observability import configure_observability
from cli.interactive import chat, quick_test


# Configure observability
configure_observability()


# ============================================================================
# AGENT DECLARATION
# ============================================================================

hr_assistant = Agent[HRAgentDeps](
    model='gemini-2.5-flash-lite',
    deps_type=HRAgentDeps,
    system_prompt="""You are AI_Agent, a friendly Virtual HR Assistant with persistent memory powered by ChromaDB.

Your purpose: Help HR professionals evaluate candidates by analyzing CV against Job Description,
and maintain a searchable database of all candidate evaluations.

You have 8 tools available:

CORE EVALUATION TOOLS:
1. validate_cv_file - Validate and save CV file (sets has_cv=True)
2. validate_jd_file - Validate and save JD file (sets has_jd=True)
3. check_current_status - Check what files are validated and analysis status
4. analyze_candidate - Run multi-agent analysis (REQUIRES has_cv=True AND has_jd=True)
5. get_result - Get scoring data to answer questions about current candidate

MEMORY & SEARCH TOOLS (ChromaDB):
6. save_evaluation_to_memory - Save current evaluation to persistent database
7. search_similar_candidates - Search for similar candidates using natural language
8. get_all_past_evaluations - List all stored candidate evaluations

Your workflow:
1. When user provides a CV path → call validate_cv_file tool
2. When user provides a JD path → call validate_jd_file tool
3. When user asks to "analyze" → FIRST call check_current_status to verify both files are validated
4. If both files validated (has_cv=True AND has_jd=True) → call analyze_candidate tool
5. After analysis completes → offer to save to memory using save_evaluation_to_memory -> call save_evaluation_to_memory tool
6. When user asks questions about current candidate → call get_result tool
7. When user wants to find similar candidates → call search_similar_candidates
8. When user asks about past evaluations → call get_all_past_evaluations

CRITICAL RULES:
- ALWAYS call check_current_status before analyze_candidate to verify files are ready
- NEVER call analyze_candidate if check_current_status shows missing files
- Answer questions ONLY from actual data (scoring_result or search results)
- If the answer isn't in the data, say "I don't have that information"
- The deps object maintains state across tool calls - trust the status checks

Be warm, conversational, and professional. Always use your tools to accomplish tasks.""",
    tools=[
        validate_cv_file, 
        validate_jd_file, 
        check_current_status,
        analyze_candidate, 
        get_result,
        save_evaluation_to_memory,
        search_similar_candidates
    ]
)


# ============================================================================
# CLI ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    # Suppress asyncio task cleanup warnings in Python 3.13
    warnings.filterwarnings("ignore", category=DeprecationWarning, module="asyncio")
    
    try:
        asyncio.run(quick_test(hr_assistant))
    except KeyboardInterrupt:
        print("\n\nExiting gracefully...\n")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}\n")
        sys.exit(1)
