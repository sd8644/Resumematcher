from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Job, Resume, User
from ..schemas import CandidateOut, JobIn, JobOut, ResumeOut
from ..security import current_user, require_recruiter
from ..services.embeddings import embed
from ..services.matching import score_pair
from ..services.skills import extract_skills

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("", response_model=JobOut, status_code=201)
def create_job(body: JobIn, db: Session = Depends(get_db), user: User = Depends(require_recruiter)):
    text = f"{body.title}\n{body.description}"
    required = sorted({s.lower() for s in body.required_skills}) if body.required_skills else extract_skills(text)
    job = Job(
        recruiter_id=user.id,
        title=body.title,
        company=body.company,
        description=body.description,
        required_skills=required,
        embedding=embed(text),
    )
    db.add(job)
    db.commit()
    return job


@router.get("", response_model=list[JobOut])
def list_jobs(db: Session = Depends(get_db), _: User = Depends(current_user)):
    return list(db.scalars(select(Job).order_by(Job.created_at.desc()).limit(100)))


@router.get("/{job_id}/candidates", response_model=list[CandidateOut])
def candidates(
    job_id: int,
    top_k: int = 10,
    db: Session = Depends(get_db),
    user: User = Depends(require_recruiter),
):
    job = db.get(Job, job_id)
    if not job or job.recruiter_id != user.id:
        raise HTTPException(404, "Job not found")
    top_k = max(1, min(top_k, 50))
    distance = Resume.embedding.cosine_distance(job.embedding).label("distance")
    rows = db.execute(select(Resume, distance).order_by(distance).limit(top_k)).all()

    out = []
    for resume, dist in rows:
        details = score_pair(resume.text, resume.skills, job.required_skills,
                             list(job.embedding), dist)
        out.append(CandidateOut(resume=ResumeOut.model_validate(resume), **details))
    out.sort(key=lambda c: c.score, reverse=True)
    return out
