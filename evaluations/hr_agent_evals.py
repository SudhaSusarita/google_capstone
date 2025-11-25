"""
Pydantic Evals for HR Agent
Evaluate the multi-agent system performance
"""

import asyncio
from pathlib import Path
from typing import Any

from pydantic_evals import Case, Dataset
from pydantic_evals.evaluators import LLMJudge

from agent.hr_agent import hr_assistant
from model.agent_model import HRAgentDeps


# Custom evaluator for fit category assessment
fit_category_judge = LLMJudge(
    rubric="""
    You are evaluating an HR candidate assessment system.
    
    Score based on whether the response correctly identifies the fit category:
    - 1.0: Correctly identifies "Best Fit" or equivalent (90%+ match)
    - 0.5: Identifies "Good Fit" or partially correct
    - 0.0: Wrong fit category or missing
    """,
    model="google:gemini-2.5-flash-lite"
)


# Custom evaluator for comprehensive response
comprehensiveness_judge = LLMJudge(
    rubric="""
    You are evaluating an HR assistant's response quality.
    
    Score based on:
    - Does it answer the question directly?
    - Is it specific and detailed?
    - Does it use data/evidence?
    
    Scoring:
    - 1.0: Comprehensive, specific, evidence-based
    - 0.7: Good but missing some detail
    - 0.4: Basic answer, lacking depth
    - 0.0: Unhelpful or off-topic
    """,
    model="google:gemini-2.5-flash-lite"
)


# Helper function to run agent with test data
async def run_agent_with_test_files(user_prompt: str) -> str:
    """Run the agent with test CV and JD files"""
    print(f"   🔄 Running agent for: {user_prompt[:50]}...")
    
    trial_data = Path(__file__).parent.parent / "trial_data"
    cv_path = str(trial_data / "John_Doe_CV.txt")
    jd_path = str(trial_data / "JD.txt")
    
    deps = HRAgentDeps()
    message_history = []
    
    # Simulate file validation
    print("      • Validating files...")
    response1 = await hr_assistant.run(
        f"I have a CV at {cv_path}",
        deps=deps,
        message_history=message_history
    )
    
    response2 = await hr_assistant.run(
        f"I have a JD at {jd_path}",
        deps=deps,
        message_history=message_history
    )
    
    # Run analysis
    print("      • Running analysis...")
    response3 = await hr_assistant.run(
        "Please analyze the candidate",
        deps=deps,
        message_history=message_history
    )
    
    # Get answer to the actual question
    print("      • Getting answer...")
    final_response = await hr_assistant.run(
        user_prompt,
        deps=deps,
        message_history=message_history
    )
    
    print(f"      ✓ Complete")
    
    return final_response.data


# Main evaluation function for the dataset
def evaluate_hr_agent(inputs: str) -> str:
    """Wrapper to run async agent evaluation"""
    return asyncio.run(run_agent_with_test_files(inputs))


# Evaluation Dataset
hr_agent_dataset = Dataset[str, str, Any](
    cases=[
        Case(
            name="fit_category_identification",
            inputs="What is the fit category for this candidate?",
            expected_output="Best Fit",
            metadata={"difficulty": "easy", "category": "classification"},
            evaluators=(fit_category_judge,),
        ),
        Case(
            name="match_percentage_accuracy",
            inputs="What is the match percentage?",
            expected_output="90% or higher",
            metadata={"difficulty": "easy", "category": "metrics"},
            evaluators=(comprehensiveness_judge,),
        ),
        Case(
            name="strengths_identification",
            inputs="What are the candidate's main strengths?",
            expected_output="Full stack development, React, Node.js, AWS, mentoring",
            metadata={"difficulty": "medium", "category": "analysis"},
            evaluators=(comprehensiveness_judge,),
        ),
        Case(
            name="gaps_identification",
            inputs="What gaps does the candidate have?",
            expected_output="Azure, GraphQL",
            metadata={"difficulty": "medium", "category": "analysis"},
            evaluators=(comprehensiveness_judge,),
        ),
        Case(
            name="screening_questions_generation",
            inputs="What screening questions should HR ask?",
            expected_output="Questions about microservices, mentoring, technical skills",
            metadata={"difficulty": "hard", "category": "generation"},
            evaluators=(comprehensiveness_judge,),
        ),
        Case(
            name="recommendation_clarity",
            inputs="What is your recommendation for this candidate?",
            expected_output="Recommend for next round",
            metadata={"difficulty": "medium", "category": "recommendation"},
            evaluators=(comprehensiveness_judge,),
        ),
        Case(
            name="conversation_memory_test",
            inputs="What was the fit category you mentioned earlier?",
            expected_output="Best Fit",
            metadata={"difficulty": "easy", "category": "memory"},
            evaluators=(fit_category_judge,),
        ),
    ],
    evaluators=[],
)


def run_evaluations():
    """Run all evaluations and print results"""
    print("🧪 Running HR Agent Evaluations...")
    print("=" * 80)
    print("⚠️  Note: This will take 5-10 minutes (running full multi-agent system)")
    print("💡 For quick testing, use: python3 -m capstone.evaluations.quick_eval")
    print("=" * 80)
    print()
    
    total_cases = len(hr_agent_dataset.cases)
    print(f"Running {total_cases} test cases with LLMJudge evaluation...\n")
    
    report = hr_agent_dataset.evaluate_sync(evaluate_hr_agent)
    
    print("\n" + "=" * 80)
    print("📊 EVALUATION RESULTS")
    print("=" * 80)
    
    report.print()
    
    # Print summary statistics
    print("\n" + "=" * 80)
    print("📈 SUMMARY STATISTICS")
    print("=" * 80)
    
    total_cases = len(report.case_results)
    passed_cases = sum(1 for r in report.case_results if r.overall_score >= 0.7)
    avg_score = sum(r.overall_score for r in report.case_results) / total_cases if total_cases > 0 else 0
    
    print(f"\nTotal Test Cases: {total_cases}")
    print(f"Passed (≥0.7): {passed_cases}")
    print(f"Pass Rate: {passed_cases/total_cases*100:.1f}%")
    print(f"Average Score: {avg_score:.2f}")
    
    # Category breakdown
    print("\n📊 Performance by Category:")
    categories = {}
    for result in report.case_results:
        category = result.case.metadata.get('category', 'unknown')
        if category not in categories:
            categories[category] = []
        categories[category].append(result.overall_score)
    
    for category, scores in sorted(categories.items()):
        avg = sum(scores) / len(scores)
        print(f"  {category}: {avg:.2f} ({len(scores)} cases)")
    
    return report


if __name__ == "__main__":
    run_evaluations()

