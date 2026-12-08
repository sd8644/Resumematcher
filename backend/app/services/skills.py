from functools import lru_cache
from pathlib import Path

import spacy
from spacy.matcher import PhraseMatcher

SKILLS_FILE = Path(__file__).resolve().parent.parent / "data" / "skills.txt"

# Aliases normalised to a canonical skill name
ALIASES = {
    "js": "javascript", "ts": "typescript", "node": "node.js", "nodejs": "node.js",
    "reactjs": "react", "postgres": "postgresql", "k8s": "kubernetes",
    "sklearn": "scikit-learn", "ml": "machine learning", "dl": "deep learning",
    "natural language processing": "nlp", "large language model": "llm",
    "large language models": "llm", "huggingface": "hugging face",
    "restful api": "rest api", "restful apis": "rest api", "rest apis": "rest api",
    "ci cd": "ci/cd", "cicd": "ci/cd", "pytorch lightning": "pytorch",
}


@lru_cache(maxsize=1)
def _matcher() -> tuple[spacy.language.Language, PhraseMatcher]:
    # blank pipeline: tokenizer only, no model download needed
    nlp = spacy.blank("en")
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    canon = [s.strip().lower() for s in SKILLS_FILE.read_text().splitlines() if s.strip()]
    matcher.add("SKILL", [nlp.make_doc(s) for s in canon])
    matcher.add("ALIAS", [nlp.make_doc(a) for a in ALIASES])
    return nlp, matcher


def extract_skills(text: str) -> list[str]:
    nlp, matcher = _matcher()
    doc = nlp.make_doc(text[:100_000])
    found: set[str] = set()
    for _, start, end in matcher(doc):
        span = doc[start:end].text.lower()
        found.add(ALIASES.get(span, span))
    return sorted(found)


def skill_gap(required: list[str], have: list[str]) -> tuple[list[str], list[str], float]:
    req, got = set(required), set(have)
    matched = sorted(req & got)
    missing = sorted(req - got)
    coverage = len(matched) / len(req) if req else 0.0
    return matched, missing, coverage
