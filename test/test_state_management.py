"""
Test script to verify state management in HR Agent
This ensures deps object properly maintains state across tool calls
"""

import asyncio
from pathlib import Path
from agent.hr_agent import hr_assistant
from model.agent_model import HRAgentDeps


async def test_state_persistence():
    """Test that deps state persists across multiple run() calls"""
    print("🧪 Testing State Persistence\n")
    print("=" * 80)
    
    # Create deps and message history
    deps = HRAgentDeps()
    message_history = []
    
    storage = Path(__file__).parent / "storage"
    cv_path = str(storage / "John_Doe_CV.txt")
    jd_path = str(storage / "JD.txt")
    
    # Step 1: Validate CV
    print("\n📝 Step 1: Validate CV")
    print(f"Before: has_cv={deps.has_cv}, cv_path={deps.cv_path}")
    response1 = await hr_assistant.run(
        f"I have a CV at {cv_path}",
        deps=deps,
        message_history=message_history
    )
    print(f"Agent: {response1.data}")
    print(f"After: has_cv={deps.has_cv}, cv_path={deps.cv_path}")
    assert deps.has_cv == True, "❌ FAILED: has_cv should be True after validation"
    print("✅ PASSED: CV state persisted")
    
    # Step 2: Validate JD
    print("\n📝 Step 2: Validate JD")
    print(f"Before: has_jd={deps.has_jd}, jd_path={deps.jd_path}")
    response2 = await hr_assistant.run(
        f"I have a JD at {jd_path}",
        deps=deps,
        message_history=message_history
    )
    print(f"Agent: {response2.data}")
    print(f"After: has_jd={deps.has_jd}, jd_path={deps.jd_path}")
    assert deps.has_jd == True, "❌ FAILED: has_jd should be True after validation"
    print("✅ PASSED: JD state persisted")
    
    # Step 3: Check status
    print("\n📝 Step 3: Check Current Status")
    print(f"State: has_cv={deps.has_cv}, has_jd={deps.has_jd}, scoring_complete={deps.scoring_complete}")
    response3 = await hr_assistant.run(
        "What's the current status?",
        deps=deps,
        message_history=message_history
    )
    print(f"Agent: {response3.data}")
    
    # Step 4: Analyze
    print("\n📝 Step 4: Request Analysis")
    print(f"Before: scoring_complete={deps.scoring_complete}")
    response4 = await hr_assistant.run(
        "Please analyze the candidate",
        deps=deps,
        message_history=message_history
    )
    print(f"Agent: {response4.data}")
    print(f"After: scoring_complete={deps.scoring_complete}")
    
    if deps.scoring_complete:
        print("✅ PASSED: Analysis completed successfully")
    else:
        print("⚠️  WARNING: Analysis may not have completed")
    
    # Step 5: Verify conversation memory
    print("\n📝 Step 5: Test Conversation Memory")
    response5 = await hr_assistant.run(
        "Can you remind me what files I provided?",
        deps=deps,
        message_history=message_history
    )
    print(f"Agent: {response5.data}")
    
    print("\n" + "=" * 80)
    print("🎉 State Management Test Complete!")
    print(f"\nFinal State:")
    print(f"  has_cv: {deps.has_cv}")
    print(f"  has_jd: {deps.has_jd}")
    print(f"  scoring_complete: {deps.scoring_complete}")
    print(f"  message_history length: {len(message_history)} messages")


if __name__ == "__main__":
    asyncio.run(test_state_persistence())

