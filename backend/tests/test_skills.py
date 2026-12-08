from app.services.skills import extract_skills, skill_gap
from app.services.parser import split_sentences


def test_extract_skills_with_aliases():
    text = "Built REST APIs with FastAPI and Postgres, deployed on k8s using Docker. Strong ML background (sklearn, PyTorch)."
    skills = extract_skills(text)
    for s in ["fastapi", "postgresql", "kubernetes", "docker", "machine learning", "scikit-learn", "pytorch", "rest api"]:
        assert s in skills


def test_skill_gap():
    matched, missing, coverage = skill_gap(["python", "docker", "aws"], ["python", "docker"])
    assert matched == ["docker", "python"]
    assert missing == ["aws"]
    assert round(coverage, 2) == 0.67


def test_split_sentences_drops_short_fragments():
    text = "Skills\n• Built a recommendation engine serving 1M users daily.\n• Python"
    assert split_sentences(text) == ["Built a recommendation engine serving 1M users daily."]
