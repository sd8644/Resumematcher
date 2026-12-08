from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(default="candidate", pattern="^(candidate|recruiter)$")


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    role: str


class ResumeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    filename: str
    skills: list[str]
    created_at: datetime


class JobIn(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    company: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=30)
    required_skills: list[str] | None = None  # auto-extracted from description if omitted


class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    company: str
    required_skills: list[str]
    created_at: datetime


class Evidence(BaseModel):
    sentence: str
    similarity: float


class MatchOut(BaseModel):
    job: JobOut
    score: float                 # 0-100 combined score
    semantic_score: float        # 0-100 embedding similarity
    skill_score: float           # 0-100 required-skill coverage
    matched_skills: list[str]
    missing_skills: list[str]
    evidence: list[Evidence]     # resume sentences that drove the match


class CandidateOut(BaseModel):
    resume: ResumeOut
    score: float
    semantic_score: float
    skill_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    evidence: list[Evidence]
