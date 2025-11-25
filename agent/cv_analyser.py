import json
import re
from pathlib import Path

from pydantic_ai import Agent


async def cv_analyser(cv_path: str = None):
    """
    Analyze CV and return structured JSON
    
    Args:
        cv_path: Optional path to CV file. If None, uses default John_Doe_CV.txt
    
    Returns:
        JSON string with CV analysis
    """
    agent = Agent(
        model='gemini-2.5-flash-lite',
        instructions="""
        1) Read the CV
        2) Read the job title
        3)Read the location
        4)Read the skills
        5)Read the experiences from each
        6)Look for any leadership roles in past
        7)Looks for portfolios ,github profiles, linkedIN links
        8)Based on the above , write a paragraph about the candidate which will cover all the above points that are useful for job search and what improvements has been made from first experience to last, and estimate learning curve score
        9) Output has to be valid JSON format
         """)
    
    # Use provided path or default
    if cv_path:
        cv_file = Path(cv_path)
    else:
        cv_file = Path(__file__).parent.parent / "trial_data" / "John_Doe_CV.txt"
    
    with open(cv_file, "r", encoding="utf-8") as f:
        document_text = f.read()

    result = await agent.run(document_text)
    clean_output = re.sub(r"^```json\n", "", result.output)
    clean_output = re.sub(r"\n```$", "", clean_output)
    
    cv_dict = json.loads(clean_output)
    return json.dumps(cv_dict, indent=2)