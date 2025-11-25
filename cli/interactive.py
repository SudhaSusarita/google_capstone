"""
Interactive CLI for HR Agent
Provides chat and test interfaces
"""

import asyncio
from pathlib import Path

from model.agent_model import HRAgentDeps
from services.pii_guardrail_service import get_guardrail_service


async def chat(hr_assistant):
    """Interactive chat session with conversation memory and PII protection"""
    print("=" * 80)
    print("💼 HR ASSISTANT - ALEX (with PII Protection)")
    print("=" * 80)
    print()
    
    deps = HRAgentDeps()
    message_history = []  # 🧠 Conversation memory - stores all messages
    guardrail = get_guardrail_service()
    
    try:
        # Initial greeting
        greeting = await hr_assistant.run(
            "Introduce yourself briefly and ask for CV and JD file paths", 
            deps=deps,
            message_history=message_history  # Pass history to remember conversation
        )
        print(f"AI_Agent: {greeting.data}\n")
        
        # Conversation loop
        while True:
            try:
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                # Apply PII guardrail to user input
                redacted_input, pii_report = guardrail.redact_with_report(user_input)
                
                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    farewell = await hr_assistant.run(
                        "Say goodbye warmly", 
                        deps=deps,
                        message_history=message_history
                    )
                    print(f"\nAI_Agent: {farewell.data}\n")
                    break
                
                # Let agent handle everything via tools - with memory and PII protection!
                response = await hr_assistant.run(
                    redacted_input,  # Use PII-redacted input
                    deps=deps,
                    message_history=message_history  # Agent remembers all previous messages
                )
                print(f"\nAI_Agent: {response.data}\n")
                
            except KeyboardInterrupt:
                print("\n\nGoodbye! 👋\n")
                break
            except Exception as e:
                print(f"\nError: {e}\n")
    
    finally:
        # Ensure cleanup
        await asyncio.sleep(0.1)  # Give tasks time to complete


async def quick_test(hr_assistant):
    """Quick test with sample files, conversation memory, and ChromaDB"""
    print("🧪 Quick Test Mode - Agent Delegation Pattern with ChromaDB\n")
    
    trial_data = Path(__file__).parent.parent / "trial_data"
    cv_path = str(trial_data / "John_Doe_CV.txt")
    jd_path = str(trial_data / "JD.txt")
    
    deps = HRAgentDeps()
    message_history = []  # 🧠 Conversation memory
    
    # Test conversation with agent delegation and ChromaDB
    prompts = [
        "Hello!",
        f"I have a CV at {cv_path}",
        f"I have a JD at {jd_path}",
        "What's the current status?",  # Test status check
         "Please analyze them",  # This should trigger: check_current_status → analyze_candidate
        "What's the fit category?",
        "What are the main strengths?",
        "Can you remind me what the fit category was?",  # Test conversation memory
         "Please save this evaluation to memory",  # Test ChromaDB storage
        "How many evaluations do we have in total?",  # Test retrieval
        "Search for candidates with full stack development experience",  # Test semantic search
    ]
    
    try:
        for prompt in prompts:
            print(f"You: {prompt}")
            response = await hr_assistant.run(
                prompt, 
                deps=deps,
                message_history=message_history  # Agent remembers previous conversation
            )
            print(f"AI_Agent: {response.output}\n")
    
    except Exception as e:
        print(f"Error during test: {e}")
        raise

