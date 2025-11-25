"""
Quick Evaluation - Simplified and Fast
Tests basic functionality without full LLM evaluation
"""

import asyncio
from pathlib import Path

from agent.hr_agent import hr_assistant
from model.agent_model import HRAgentDeps


async def quick_eval():
    """Quick evaluation without LLMJudge - much faster"""
    print("=" * 80)
    print("⚡ QUICK EVALUATION - Fast Functional Testing")
    print("=" * 80)
    print()
    
    trial_data = Path(__file__).parent.parent / "trial_data"
    cv_path = str(trial_data / "John_Doe_CV.txt")
    jd_path = str(trial_data / "JD.txt")
    
    deps = HRAgentDeps()
    message_history = []
    
    tests = [
        {
            "name": "File Validation - CV",
            "prompt": f"I have a CV at {cv_path}",
            "expected_keywords": ["validated", "saved", "CV"],
        },
        {
            "name": "File Validation - JD",
            "prompt": f"I have a JD at {jd_path}",
            "expected_keywords": ["validated", "saved", "JD"],
        },
        {
            "name": "Status Check",
            "prompt": "What's the current status?",
            "expected_keywords": ["CV", "JD", "validated"],
        },
        {
            "name": "Candidate Analysis",
            "prompt": "Please analyze the candidate",
            "expected_keywords": ["analysis", "complete", "fit"],
        },
        {
            "name": "Fit Category Retrieval",
            "prompt": "What's the fit category?",
            "expected_keywords": ["fit"],
        },
        {
            "name": "Conversation Memory",
            "prompt": "What was the fit category you just mentioned?",
            "expected_keywords": ["fit"],
        },
    ]
    
    passed = 0
    total = len(tests)
    
    for i, test in enumerate(tests, 1):
        print(f"\n[{i}/{total}] Testing: {test['name']}")
        print(f"   Prompt: {test['prompt'][:60]}...")
        
        try:
            response = await hr_assistant.run(
                test['prompt'],
                deps=deps,
                message_history=message_history
            )
            
            response_text = response.output.lower()
            
            # Check if expected keywords are present
            found_keywords = [kw for kw in test['expected_keywords'] if kw.lower() in response_text]
            
            if found_keywords:
                print(f"   ✅ PASS - Found: {found_keywords}")
                passed += 1
            else:
                print(f"   ❌ FAIL - Missing keywords: {test['expected_keywords']}")
                print(f"   Response: {response.output[:100]}...")
        
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 QUICK EVALUATION RESULTS")
    print("=" * 80)
    print(f"\nPassed: {passed}/{total} ({passed/total*100:.1f}%)")
    print(f"Status: {'✅ ALL TESTS PASSED' if passed == total else '⚠️ SOME TESTS FAILED'}")
    
    # Test summary
    print("\n✅ Capabilities Verified:")
    if passed >= 2:
        print("   • File validation working")
    if passed >= 3:
        print("   • Status checking working")
    if passed >= 4:
        print("   • Multi-agent analysis working")
    if passed >= 5:
        print("   • Data retrieval working")
    if passed >= 6:
        print("   • Conversation memory working")
    
    print("\n💡 For full LLM-based evaluation (slower):")
    print("   python3 -m capstone.evaluations.hr_agent_evals")
    
    print("\n" + "=" * 80)
    
    return passed, total


if __name__ == "__main__":
    passed, total = asyncio.run(quick_eval())
    exit(0 if passed == total else 1)

