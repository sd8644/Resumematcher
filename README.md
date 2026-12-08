# AI Resume Analyzer & Job Matcher

- `backend/`  FastAPI + PostgreSQL/pgvector + sentence-transformers
- `frontend/` React (Vite) web app

## Run everything
```bash
# 1) API + database
docker compose up --build            # http://localhost:8000/docs

# 2) Web app (new terminal)
cd frontend
npm install
npm run dev                          # http://localhost:5173
```

## Try it
1. Register a **recruiter** account and post 2-3 jobs (log out afterwards).
2. Register a **candidate** account and upload a PDF resume.
3. See ranked jobs with a score, matched/missing skills and the resume sentences that drove the match.
4. Log back in as the recruiter and use "View candidates" on a job.

## Scoring
`score = 0.6 * semantic similarity + 0.4 * required-skill coverage`

## Config
Set `VITE_API_URL` in `frontend/.env` if the API is not on http://localhost:8000.
