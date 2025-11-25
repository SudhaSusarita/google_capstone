from pydantic import BaseModel


class JDInfo(BaseModel):
    JobTitle: str
    RoleType: str
    Focus: str
    CoreExpectations: dict
    CandidateProfileSummary: dict
    MinimumThresholdForStrongCandidacy: list[str]
    Notes: str


class HRContext(BaseModel):
    """Context containing scorer results for HR questions"""
    scoring_data: str


class HRAgentDeps(BaseModel):
    """Dependencies for HR Agent conversational workflow"""
    cv_path: str | None = None
    jd_path: str | None = None
    has_cv: bool = False
    has_jd: bool = False
    validation_messages: list[str] = []
    scoring_complete: bool = False
    scoring_result: str | None = None