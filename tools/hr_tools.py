"""
HR Agent Tools
All tool functions for the HR Assistant agent
"""

import json
from pydantic_ai import RunContext

from model.agent_model import HRAgentDeps
from services.file_validation_service import validate_and_save_file
from services.candidate_memory_service import get_memory_service


def validate_cv_file(ctx: RunContext[HRAgentDeps], file_path: str) -> str:
    """
    Validate and save a candidate's CV file.
    
    Args:
        file_path: Path to the CV file (.txt format)
    
    Returns:
        Validation result message
    """
    result = validate_and_save_file(file_path, 'cv')
    
    if result.is_valid:
        ctx.deps.cv_path = result.saved_path
        ctx.deps.has_cv = True
        return f"✅ CV validated and saved. Path: {result.saved_path}"
    else:
        return f"❌ CV validation failed: {result.error_message}"


def validate_jd_file(ctx: RunContext[HRAgentDeps], file_path: str) -> str:
    """
    Validate and save a Job Description file.
    
    Args:
        file_path: Path to the JD file (.txt format)
    
    Returns:
        Validation result message
    """
    result = validate_and_save_file(file_path, 'jd')
    
    if result.is_valid:
        ctx.deps.jd_path = result.saved_path
        ctx.deps.has_jd = True
        return f"✅ JD validated and saved. Path: {result.saved_path}"
    else:
        return f"❌ JD validation failed: {result.error_message}"


def check_current_status(ctx: RunContext[HRAgentDeps]) -> str:
    """
    Check the current status of file validation and analysis.
    Use this to verify what files have been validated before proceeding.

    Returns:
        Current status of CV, JD, and analysis
    """
    status = "📊 Current Status:\n\n"

    if ctx.deps.has_cv:
        status += f"✅ CV: Validated\n   Path: {ctx.deps.cv_path}\n\n"
    else:
        status += "❌ CV: Not validated yet\n\n"

    if ctx.deps.has_jd:
        status += f"✅ JD: Validated\n   Path: {ctx.deps.jd_path}\n\n"
    else:
        status += "❌ JD: Not validated yet\n\n"

    if ctx.deps.scoring_complete:
        status += "✅ Analysis: Complete\n"
        status += "   You can now ask questions about the results or save to memory.\n"
    else:
        if ctx.deps.has_cv and ctx.deps.has_jd:
            status += "⏳ Analysis: Ready to run\n"
            status += "   Both files validated. Call analyze_candidate to start analysis.\n"
        else:
            status += "⏳ Analysis: Waiting for files\n"
            missing = []
            if not ctx.deps.has_cv:
                missing.append("CV")
            if not ctx.deps.has_jd:
                missing.append("JD")
            status += f"   Missing: {', '.join(missing)}\n"

    return status


async def analyze_candidate(ctx: RunContext[HRAgentDeps]) -> str:
    """
    Run multi-agent analysis. Agent delegation to Scorer Agent.
    
    This tool delegates to the Scorer Agent which orchestrates CV and JD analyzers.
    
    Returns:
        Analysis results
    """
    if not ctx.deps.has_cv or not ctx.deps.has_jd:
        return "❌ Cannot analyze - need both validated CV and JD files first"
    
    if ctx.deps.scoring_complete:
        return "ℹ️ Analysis already completed. Results are available."
    
    # Agent delegation - HR Agent delegates to Scorer Agent
    from agent.scorer import scorer
    
    scoring_result = await scorer(ctx.deps.cv_path, ctx.deps.jd_path)
    ctx.deps.scoring_result = scoring_result
    ctx.deps.scoring_complete = True
    
    return f"✅ Analysis complete! Scoring data is ready.\n\nPreview: {scoring_result[:200]}..."


def get_result(ctx: RunContext[HRAgentDeps]) -> str:
    """
    Get the complete scoring report to answer user questions.
    
    This provides the full JSON scoring data that contains:
    - fitCategory (Best Fit / Good Fit / Medium Fit)
    - matchPercentage
    - matchingSummary (strengths, gaps, learningPotential)
    - hrScreeningQuestions
    - recommendation
    
    Use this data to answer user questions about the candidate's fit.
    """
    if not ctx.deps.scoring_complete:
        return "❌ No analysis completed yet. Run analyze_candidate first."
    
    return ctx.deps.scoring_result


def save_evaluation_to_memory(ctx: RunContext[HRAgentDeps], candidate_name: str = None) -> str:
    """
    Save the current evaluation to persistent storage (ChromaDB).
    This allows you to search and retrieve this evaluation later.
    
    Args:
        candidate_name: Optional name for the candidate (default: extracted from CV filename)
    
    Returns:
        Confirmation message with document ID
    """
    if not ctx.deps.scoring_complete:
        return "❌ No analysis to save. Run analyze_candidate first."
    
    try:
        memory_service = get_memory_service()
        
        # Validate scoring_result is valid JSON before saving
        try:
            json.loads(ctx.deps.scoring_result)
        except json.JSONDecodeError as e:
            return f"❌ Cannot save: Scoring result is not valid JSON. Error: {str(e)}"
        
        doc_id = memory_service.store_evaluation(
            cv_path=ctx.deps.cv_path,
            jd_path=ctx.deps.jd_path,
            scoring_result=ctx.deps.scoring_result,
            candidate_name=candidate_name
        )
        
        total_count = memory_service.count_evaluations()
        return f"✅ Evaluation saved to memory! ID: {doc_id}\n📊 Total evaluations stored: {total_count}"
    
    except Exception as e:
        error_msg = str(e)
        if "Failed to store evaluation" in error_msg:
            return f"❌ Failed to save evaluation to ChromaDB.\n\nError: {error_msg}\n\nTip: The evaluation data may be too large or contain invalid characters."
        return f"❌ Failed to save evaluation: {error_msg}"


def search_similar_candidates(
    ctx: RunContext[HRAgentDeps], 
    query: str, 
    n_results: int = 5
) -> str:
    """
    Search for similar candidates using semantic search.
    
    Args:
        query: Natural language query (e.g., "Python developers with AWS experience")
        n_results: Number of results to return (default: 5)
    
    Returns:
        List of matching candidates with their fit scores
    """
    try:
        memory_service = get_memory_service()
        results = memory_service.search_similar_candidates(query, n_results)
        
        if not results:
            return "No matching candidates found in memory."
        
        output = f"🔍 Found {len(results)} similar candidates:\n\n"
        for i, candidate in enumerate(results, 1):
            output += f"{i}. {candidate['candidate_name']}\n"
            output += f"   Fit: {candidate['fit_category']} ({candidate['match_percentage']}%)\n"
            output += f"   Evaluated: {candidate['timestamp']}\n"
            output += f"   ID: {candidate['id']}\n\n"
        
        return output
    
    except Exception as e:
        return f"❌ Search failed: {str(e)}"

