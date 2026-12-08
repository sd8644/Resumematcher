import numpy as np

from ..schemas import Evidence
from .embeddings import embed_many
from .parser import split_sentences
from .skills import skill_gap

SEMANTIC_WEIGHT = 0.6
SKILL_WEIGHT = 0.4


def combine(semantic: float, skill_coverage: float, has_required: bool) -> float:
    """Return a 0-100 score. If the job lists no skills, rely on semantics alone."""
    semantic = max(0.0, min(1.0, semantic))
    if not has_required:
        return round(semantic * 100, 1)
    return round((SEMANTIC_WEIGHT * semantic + SKILL_WEIGHT * skill_coverage) * 100, 1)


def explain(resume_text: str, job_vec: list[float], top_n: int = 3) -> list[Evidence]:
    """Which resume sentences are most similar to the job? (embeddings are normalised -> dot = cosine)"""
    sentences = split_sentences(resume_text)
    if not sentences:
        return []
    mat = embed_many(sentences)
    sims = mat @ np.asarray(job_vec)
    top = np.argsort(-sims)[:top_n]
    return [Evidence(sentence=sentences[i], similarity=round(float(sims[i]), 3)) for i in top]


def score_pair(resume_text: str, resume_skills: list[str], required: list[str],
               job_vec: list[float], cosine_distance: float) -> dict:
    semantic = 1.0 - float(cosine_distance)
    matched, missing, coverage = skill_gap(required, resume_skills)
    return {
        "score": combine(semantic, coverage, bool(required)),
        "semantic_score": round(max(0.0, semantic) * 100, 1),
        "skill_score": round(coverage * 100, 1),
        "matched_skills": matched,
        "missing_skills": missing,
        "evidence": explain(resume_text, job_vec),
    }
