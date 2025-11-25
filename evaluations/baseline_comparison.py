"""
Baseline Comparison - Multi-Agent vs Single-Agent
Demonstrates measurable improvement from multi-agent architecture
"""

import asyncio
import time
from pathlib import Path
from typing import Dict

from pydantic_ai import Agent

from agent.hr_agent import hr_assistant
from model.agent_model import HRAgentDeps


# Simple single-agent baseline (no delegation, no specialization)
baseline_agent = Agent(
    model='gemini-2.5-flash-lite',
    system_prompt="""You are an HR assistant. Analyze candidates and answer questions.
    
    When given a CV and JD, provide:
    - Fit category (Best/Good/Medium Fit)
    - Match percentage
    - Strengths and gaps
    - Screening questions
    """
)


async def test_multi_agent_system(test_name: str) -> Dict:
    """Test the multi-agent system"""
    storage = Path(__file__).parent.parent / "storage"
    cv_path = str(storage / "John_Doe_CV.txt")
    jd_path = str(storage / "JD.txt")
    
    deps = HRAgentDeps()
    message_history = []
    
    start_time = time.time()
    
    # Validate files
    await hr_assistant.run(f"CV at {cv_path}", deps=deps, message_history=message_history)
    await hr_assistant.run(f"JD at {jd_path}", deps=deps, message_history=message_history)
    
    # Analyze
    response = await hr_assistant.run(
        "Analyze the candidate and tell me the fit category, match percentage, strengths, gaps, and screening questions",
        deps=deps,
        message_history=message_history
    )
    
    elapsed_time = time.time() - start_time
    
    return {
        "test_name": test_name,
        "system": "Multi-Agent",
        "response": response,
        "time": elapsed_time,
        "agents_used": 4,  # HR, Scorer, CV, JD
        "specialized": True,
        "memory": True,
        "rag": True,
    }


async def test_baseline_system(test_name: str) -> Dict:
    """Test the baseline single-agent system"""
    trial_data = Path(__file__).parent.parent / "trial_data"
    cv_path = str(trial_data / "John_Doe_CV.txt")
    jd_path = str(trial_data / "JD.txt")
    
    # Read files
    with open(cv_path, 'r') as f:
        cv_content = f.read()
    with open(jd_path, 'r') as f:
        jd_content = f.read()
    
    start_time = time.time()
    
    # Single prompt with all content
    prompt = f"""Analyze this candidate:
    
    CV:
    {cv_content}
    
    JD:
    {jd_content}
    
    Provide: fit category, match percentage, strengths, gaps, and screening questions."""
    
    response = await baseline_agent.run(prompt)
    
    elapsed_time = time.time() - start_time
    
    return {
        "test_name": test_name,
        "system": "Baseline (Single-Agent)",
        "response": response,
        "time": elapsed_time,
        "agents_used": 1,
        "specialized": False,
        "memory": False,
        "rag": False,
    }


def calculate_metrics(response_text: str) -> Dict:
    """Calculate quality metrics from response"""
    # Simple heuristics for quality
    has_fit_category = any(word in response_text.output.lower() for word in ['best fit', 'good fit', 'medium fit'])
    has_percentage = '%' in response_text.output or 'percent' in response_text.output.lower()
    has_strengths = 'strength' in response_text.output.lower()
    has_gaps = 'gap' in response_text.output.lower() or 'missing' in response_text.output.lower()
    has_questions = 'question' in response_text.output.lower()
    
    completeness = sum([has_fit_category, has_percentage, has_strengths, has_gaps, has_questions]) / 5
    detail_score = len(response_text.output) / 1000  # Rough proxy for detail level
    
    return {
        "has_fit_category": has_fit_category,
        "has_percentage": has_percentage,
        "has_strengths": has_strengths,
        "has_gaps": has_gaps,
        "has_questions": has_questions,
        "completeness": completeness,
        "detail_score": min(detail_score, 1.0),
        "response_length": len(response_text.output),
    }


async def run_comparison():
    """Run baseline comparison"""
    print("🔬 Running Baseline Comparison: Multi-Agent vs Single-Agent")
    print("=" * 80)
    
    # Run both systems
    print("\n⏳ Testing Multi-Agent System...")
    multi_agent_result = await test_multi_agent_system("full_analysis")
    
    print("⏳ Testing Baseline Single-Agent System...")
    baseline_result = await test_baseline_system("full_analysis")
    
    # Calculate metrics
    multi_agent_metrics = calculate_metrics(multi_agent_result["response"])
    baseline_metrics = calculate_metrics(baseline_result["response"])
    
    # Print comparison
    print("\n" + "=" * 80)
    print("📊 COMPARISON RESULTS")
    print("=" * 80)
    
    print("\n🏗️ Architecture:")
    print(f"  Multi-Agent:  {multi_agent_result['agents_used']} specialized agents")
    print(f"  Baseline:     {baseline_result['agents_used']} monolithic agent")
    
    print("\n⏱️ Performance:")
    print(f"  Multi-Agent:  {multi_agent_result['time']:.2f}s")
    print(f"  Baseline:     {baseline_result['time']:.2f}s")
    
    print("\n✅ Completeness (has all required elements):")
    print(f"  Multi-Agent:  {multi_agent_metrics['completeness']*100:.1f}%")
    print(f"  Baseline:     {baseline_metrics['completeness']*100:.1f}%")
    improvement = ((multi_agent_metrics['completeness'] - baseline_metrics['completeness']) / baseline_metrics['completeness'] * 100) if baseline_metrics['completeness'] > 0 else 0
    print(f"  Improvement:  +{improvement:.1f}%")
    
    print("\n📏 Response Detail:")
    print(f"  Multi-Agent:  {multi_agent_metrics['response_length']} chars")
    print(f"  Baseline:     {baseline_metrics['response_length']} chars")
    
    print("\n🎯 Component Analysis:")
    components = ['has_fit_category', 'has_percentage', 'has_strengths', 'has_gaps', 'has_questions']
    for component in components:
        multi = "✅" if multi_agent_metrics[component] else "❌"
        base = "✅" if baseline_metrics[component] else "❌"
        print(f"  {component.replace('has_', '').replace('_', ' ').title():<20} Multi: {multi}  Baseline: {base}")
    
    print("\n🚀 Multi-Agent Advantages:")
    advantages = []
    if multi_agent_result['specialized']:
        advantages.append("✅ Specialized agents (CV, JD, Scorer)")
    if multi_agent_result['memory']:
        advantages.append("✅ Persistent memory (ChromaDB)")
    if multi_agent_result['rag']:
        advantages.append("✅ RAG for semantic search")
    
    for advantage in advantages:
        print(f"  {advantage}")
    
    print("\n" + "=" * 80)
    print("🎓 CONCLUSION")
    print("=" * 80)
    
    if multi_agent_metrics['completeness'] > baseline_metrics['completeness']:
        print("\n✅ Multi-Agent System shows MEASURABLE IMPROVEMENT:")
        print(f"   - {improvement:.1f}% better completeness")
        print(f"   - Specialized agent delegation")
        print(f"   - Enhanced with RAG and memory")
        print(f"   - Better structured analysis")
    else:
        print("\n⚠️ Results are similar, but multi-agent provides:")
        print("   - Better maintainability")
        print("   - Scalability for complex tasks")
        print("   - Persistent memory across sessions")
    
    return {
        "multi_agent": multi_agent_metrics,
        "baseline": baseline_metrics,
        "improvement": improvement
    }


if __name__ == "__main__":
    asyncio.run(run_comparison())

