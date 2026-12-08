from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import Job, Resume, User
from ..schemas import MatchOut, ResumeOut
from ..security import current_user
from ..services.embeddings import embed
from ..services.matching import score_pair
from ..services.parser import extract_pdf_text
from ..services.skills import extract_skills

router = APIRouter(prefix="/resumes", tags=["resumes"])


def _own_resume(db: Session, user: User, resume_id: int) -> Resume:
    resume = db.get(Resume, resume_id)
    if not resume or resume.user_id != user.id:
        raise HTTPException(404, "Resume not found")
    return resume


@router.post("", response_model=ResumeOut, status_code=201)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    if file.content_type != "application/pdf" and not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(415, "Only PDF files are supported")
    data = await file.read()
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"File larger than {settings.max_upload_mb} MB")

    text = extract_pdf_text(data)
    resume = Resume(
        user_id=user.id,
        filename=file.filename or "resume.pdf",
        text=text,
        skills=extract_skills(text),
        embedding=embed(text),
    )
    db.add(resume)
    db.commit()
    return resume


@router.get("", response_model=list[ResumeOut])
def list_resumes(db: Session = Depends(get_db), user: User = Depends(current_user)):
    rows = db.scalars(select(Resume).where(Resume.user_id == user.id).order_by(Resume.created_at.desc()))
    return list(rows)


@router.get("/{resume_id}/matches", response_model=list[MatchOut])
def matches(
    resume_id: int,
    top_k: int = 5,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    resume = _own_resume(db, user, resume_id)
    top_k = max(1, min(top_k, 25))
    distance = Job.embedding.cosine_distance(resume.embedding).label("distance")
    rows = db.execute(select(Job, distance).order_by(distance).limit(top_k)).all()

    results = []
    for job, dist in rows:
        details = score_pair(resume.text, resume.skills, job.required_skills,
                             list(job.embedding), dist)
        results.append(MatchOut(job=job, **details))
    # re-rank by the combined score (vector search only used semantic similarity)
    results.sort(key=lambda m: m.score, reverse=True)
    return results


@router.delete("/{resume_id}", status_code=204)
def delete_resume(resume_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    db.delete(_own_resume(db, user, resume_id))
    db.commit()
