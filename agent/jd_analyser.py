import json
import re
from pathlib import Path
from pydantic_ai import Agent

from model.agent_model import JDInfo


async def jd_analyser(jd_path: str = None):
    """
    Analyze Job Description and return structured JSON
    
    Args:
        jd_path: Optional path to JD file. If None, uses default JD.txt
    
    Returns:
        JSON string with JD analysis
    """
    agent = Agent[JDInfo](
        model='gemini-2.5-flash-lite',
        instructions="""
        1) Reads the JD
        2) Read the job title
        3)Read through Desired skills and expected skills
        4)Skim it and write what is expected from the candidate from 100% to 80%
        5)and return structured JSON "
        "with fields: JobTitle, RoleType, Focus, CoreExpectations, "
        "CandidateProfileSummary, MinimumThresholdForStrongCandidacy, Notes.
        6)Output has to be a valid JSON format eg. {"jobTitle":"Full Stack Developer","RoleType":"Contributor"}
        7)Should not contain another text other a valid JSON format with strictly no "\n",output,agentResultOutput"
        """)

    # Use provided path or default
    if jd_path:
        jd_file = Path(jd_path)
    else:
        jd_file = Path(__file__).parent.parent / "trial_data" / "JD.txt"
    
    with open(jd_file, "r", encoding="utf-8") as f:
        document_text = f.read()

    result = await agent.run(document_text)
    clean_output = re.sub(r"^```json\n", "", result.output)
    clean_output = re.sub(r"\n```$", "", clean_output)
    
    jd_dict = json.loads(clean_output)
    return json.dumps(jd_dict, indent=2)