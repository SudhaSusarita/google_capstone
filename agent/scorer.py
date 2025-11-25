import re
import json

import json
import re

from pydantic_ai import Agent


async def scorer(cv_path: str = None, jd_path: str = None):
    """
    Multi-Agent Orchestration for Candidate Scoring
    
    This demonstrates a coordinator agent that orchestrates two sub-agents:
    1. CV Analyzer Agent - analyzes candidate CV
    2. JD Analyzer Agent - analyzes job description
    3. Coordinator Agent - orchestrates both and generates scoring
    
    Args:
        cv_path: Optional path to CV file
        jd_path: Optional path to JD file
    
    Returns:
        Dictionary with scoring results
    """
    
    # ==========================================
    # MULTI-AGENT ORCHESTRATION PATTERN
    # ==========================================
    
    # Sub-Agent 1: CV Analyzer
    async def analyze_cv_tool() -> str:
        """
        Analyze the candidate's CV to extract skills, experience, and qualifications.
        This tool invokes a specialized CV analysis agent.
        
        Returns:
            JSON string with comprehensive CV analysis
        """
        from agent.cv_analyser import cv_analyser
        return await cv_analyser(cv_path)
    
    # Sub-Agent 2: JD Analyzer
    async def analyze_jd_tool() -> str:
        """
        Analyze the job description to extract requirements and expectations.
        This tool invokes a specialized JD analysis agent.
        
        Returns:
            JSON string with comprehensive JD analysis
        """
        from agent.jd_analyser import jd_analyser
        return await jd_analyser(jd_path)
    
    # Coordinator Agent: Orchestrates sub-agents and generates scoring
    coordinator_agent = Agent(
        model='gemini-2.5-flash-lite',
        tools=[analyze_cv_tool, analyze_jd_tool],
        instructions="""
        You are a Coordinator Agent responsible for orchestrating a multi-agent candidate evaluation system.
        
        YOUR WORKFLOW:
        1. First, invoke the analyze_cv_tool() to get the CV Analyzer Agent's results
        2. Then, invoke the analyze_jd_tool() to get the JD Analyzer Agent's results
        3. Compare both analyses and generate a comprehensive scoring report
        
        You are an expert HR analyst. After receiving both analyses, provide:
        
        1. FIT ASSESSMENT:
        - Best Fit: Candidate has relevant experience in latest projects. Skills expected match exactly (90-100% match).
        - Good Fit: Candidate has relevant experience with equivalent skills. One or two missing but CV shows good learning curve (70-89% match).
        - Medium Fit: Candidate has relevant experience in projects with very good learning curve (50-69% match).
        
        2. TELEPHONIC INTERVIEW QUESTIONS:
        Generate 5-7 specific questions an HR can ask during telephonic screening to:
        - Verify skills mentioned in CV
        - Assess depth of experience in key technologies
        - Confirm project involvement and contributions
        - Evaluate learning ability and growth
        
        CRITICAL: Your response must be ONLY valid JSON. No explanations, no text before or after, no markdown.
        
        JSON Structure:
        {
          "fitCategory": "Best Fit" | "Good Fit" | "Medium Fit",
          "matchPercentage": number,
          "matchingSummary": {
            "strengths": [list of matching points],
            "gaps": [list of missing or weak areas],
            "learningPotential": "assessment of candidate's growth trajectory"
          },
          "hrScreeningQuestions": [
            {
              "question": "the question",
              "purpose": "what this question validates",
              "expectedIndicators": "what good answers should contain"
            }
          ],
          "recommendation": "detailed recommendation for next steps"
        }
        
        RULES:
        - Call both tools first to gather data
        - Return ONLY the JSON object
        - No text before the opening brace {
        - No text after the closing brace }
        - No markdown code blocks
        - No explanations
        """
    )
    
    # Coordinator Agent coordinates the multi-agent workflow
    result = await coordinator_agent.run(
        "Call both analysis tools, then return ONLY the JSON scoring report. No explanations."
    )
    
    # Extract JSON from response - handle various formats
    output = result.output.strip()
    
    # Remove markdown code blocks if present
    output = re.sub(r'^```json\s*', '', output)
    output = re.sub(r'^```\s*', '', output)
    output = re.sub(r'\s*```$', '', output)
    
    # Find the JSON object - look for first { to last }
    json_match = re.search(r'\{.*\}', output, re.DOTALL)
    if json_match:
        clean_output = json_match.group(0)
    else:
        # If no JSON found, try the whole output
        clean_output = output
    
    # Validate and reformat JSON
    try:
        result_dict = json.loads(clean_output)
        return json.dumps(result_dict, indent=2)
    except json.JSONDecodeError as e:
        # If JSON parsing fails, return error with context
        raise ValueError(f"Failed to parse scoring JSON: {e}\nOutput was: {output[:500]}")