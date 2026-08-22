# Smart Resume Screening & Candidate Ranking using GenAI

> **Status:** ✅ Core pipeline complete and working end-to-end (see [Roadmap](#roadmap) for what's built vs. planned)

An AI-powered resume screening and candidate ranking system using Generative AI, embeddings, semantic matching, and explainable candidate analysis.

## Overview

This project analyzes multiple candidate resumes against a job description and produces a ranked, explainable shortlist for recruiters. It combines structured information extraction, semantic similarity, and LLM-based reasoning — it is **not** a keyword-matching tool.

## Problem Statement

Manually screening large volumes of resumes against a job description is slow, inconsistent, and prone to bias. Simple keyword filters miss strong candidates whose resumes describe equivalent experience in different words (e.g. "built REST APIs with Spring" vs. "developed backend web services using Java Spring framework").

## Solution

The system extracts structured data from job descriptions and resumes, measures semantic similarity between them beyond exact keyword overlap, and combines this with a transparent, weighted scoring engine and an explainable analysis layer — while keeping the recruiter in the loop as the final decision-maker at every step.

## Key Features

- **Job Description Analysis** — extracts required vs. preferred skills, minimum experience, and education requirements from free-text JDs
- **Resume Parsing** — handles PDF and DOCX, tolerant of missing sections and inconsistent formatting
- **Semantic Matching** — TF-IDF cosine similarity between resume and JD text (upgradeable to a real embedding API — see [AI/GenAI Methodology](#aigenai-methodology))
- **Explainable Scoring** — a fully transparent, centrally-configured weighted score (never a black box)
- **Candidate Ranking** — sorted, explainable shortlist; never auto-rejects or auto-hires
- **Candidate Comparison** — side-by-side comparison of 2-4 selected candidates
- **AI Interview Question Generator** — technical, project, experience, and behavioral questions tailored to each candidate
- **GenAI-Powered Analysis** — qualitative candidate assessment, with a rule-based fallback so the app works with zero API keys configured

## AI/GenAI Methodology

This project deliberately separates concerns often bundled together in "AI resume tools":

| Component | Responsibility |
|---|---|
| **Embedding/Similarity Service** | Measures textual/semantic overlap between resume and JD |
| **Scoring Engine** | Pure, deterministic math — computes the final numeric score. **Never calls an LLM.** Fully unit-testable. |
| **GenAI Analysis Service** | Explains *why* a candidate scored the way they did, in natural language. **Never assigns the score or makes a hire/reject call.** |
| **Interview Question Generator** | Uses the candidate's matched skills and detected resume sections to generate relevant questions |

Both the analysis service and interview generator use **Claude (Anthropic API)** when `ANTHROPIC_API_KEY` is configured, and automatically fall back to transparent rule-based logic when it isn't — so the same code path works identically whether or not a key is present, with no crashes or degraded behavior.

## Scoring Algorithm

Final score is a weighted sum of 7 components, configured centrally in `app/config/settings.py` (never duplicated elsewhere in the codebase):

| Component | Weight |
|---|---|
| Skills Match | 30% |
| Semantic Similarity | 25% |
| Experience Match | 20% |
| Project Relevance | 10% |
| Education | 5% |
| Certifications | 5% |
| Responsibility Alignment | 5% |

Recommendation bands: **Strong Match** (≥85), **Good Match** (≥70), **Moderate Match** (≥50), **Weak Match** (<50). These are decision-support labels only — the system never auto-rejects or auto-hires a candidate.

## Planned Architecture

```
                    USER
                      |
                      v
              STREAMLIT UI
                      |
                      v
                FASTAPI API
                      |
          +-----------+-----------+
          |                       |
          v                       v
   JOB DESCRIPTION          RESUME FILES
       PROCESSING                |
          |                      v
          |                DOCUMENT PARSER
          |                      |
          +----------+-----------+
                     |
                     v
             STRUCTURED DATA
                     |
          +----------+----------+
          |                     |
          v                     v
      EMBEDDINGS             GENAI
          |                     |
          v                     v
    SEMANTIC MATCHING    AI ANALYSIS
          |                     |
          +----------+----------+
                     |
                     v
              SCORING ENGINE
                     |
                     v
             RANKING ENGINE
                     |
                     v
              DASHBOARD
```

## Technology Stack

| Layer | Choice |
|---|---|
| Frontend | Streamlit |
| Backend API | FastAPI |
| Language | Python 3.11+ |
| GenAI / LLM | LLM API (OpenAI / Anthropic — configurable) |
| Embeddings | Embedding model/API |
| Vector Search | FAISS |
| Database | SQLite (architecture ready for PostgreSQL) |
| Document Parsing | pypdf, python-docx |
| Validation | Pydantic |
| Testing | pytest |

## Project Structure

```
smart-resume-screening-genai/
│
├── app/
│   ├── main.py                     # (added in later phase)
│   ├── api/                        # FastAPI route modules
│   ├── services/                   # Business logic (parsing, matching, scoring, etc.)
│   ├── models/                     # Pydantic data models
│   ├── database/                   # DB engine + session management
│   ├── config/                     # Centralized settings (weights, env config)
│   └── utils/                      # File, text, and logging helpers
│
├── frontend/
│   └── streamlit_app.py            # (added in later phase)
│
├── tests/                          # pytest suite
├── data/sample_resumes/            # fictional sample resumes for demo/testing
├── docs/screenshots/               # architecture diagram + UI screenshots
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── LICENSE                         # (added in later phase)
```

## Installation

### Prerequisites

- Python 3.11 or higher
- Git
- An OpenAI and/or Anthropic API key

### Setup

```bash
# 1. Clone the repository
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd smart-resume-screening-genai

# 2. Create and activate a virtual environment
python3 -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# then edit .env and add your API key(s)
```

## Environment Variables

See [`.env.example`](.env.example) for the full list. At minimum you'll need one LLM provider key (`OPENAI_API_KEY` or `ANTHROPIC_API_KEY`).

**Never commit your real `.env` file.** It is already excluded via `.gitignore`.

## Running the Application

Application entry points (`app/main.py` for the API, `frontend/streamlit_app.py` for the UI) are added in later phases. This phase only establishes the project skeleton and environment.

## Roadmap

This project is being built in phases:

- [x] Phase 1 — Project setup
- [x] Phase 2 — Resume parser
- [x] Phase 3 — Job description analyzer
- [x] Phase 4 — Candidate information extraction
- [x] Phase 5 — Skill matching
- [x] Phase 6 — Embeddings *(TF-IDF fallback; swappable for a real embedding API — see `app/services/embedding_service.py`)*
- [x] Phase 7 — Semantic matching
- [x] Phase 8 — GenAI candidate analysis *(rule-based fallback when no `ANTHROPIC_API_KEY` is set — see `app/services/ai_service.py`)*
- [x] Phase 9 — Scoring engine
- [x] Phase 10 — Candidate ranking
- [x] Phase 11 — Streamlit dashboard
- [x] Phase 12 — Candidate comparison
- [x] Phase 13 — AI interview questions
- [x] Phase 14 — AI resume improvement
- [x] Phase 15 — Database (SQLite, PostgreSQL-ready)
- [x] Phase 16 — FastAPI integration
- [x] Phase 17 — Testing (44 tests: parser, JD analyzer, candidate extraction, scoring, ranking, resume improvement, database, API)
- [x] Phase 18 — Docker
- [x] Phase 19 — GitHub documentation
- [x] Phase 20 — Deployment (Streamlit Community Cloud)
- [x] Phase 21 — Portfolio and interview preparation (see `docs/PORTFOLIO.md`)

**Current state:** all 21 phases complete. The full pipeline works end-to-end — paste a JD, upload resumes, get a ranked, explainable shortlist, compare candidates, generate interview questions, and get resume improvement suggestions — runnable entirely offline with no API key. Adding an `ANTHROPIC_API_KEY` upgrades analysis, interview generation, and resume improvement from rule-based to LLM-generated automatically, with no code changes needed. Results can optionally persist to a SQLite database via the FastAPI layer.

## Quick Start (Demo)

```bash
venv\Scripts\activate.bat        # Windows
pip install -r requirements-dev.txt
streamlit run frontend/streamlit_app.py
```
Then in the browser tab that opens: paste the contents of `data/sample_job_descriptions/backend_developer.txt` into the sidebar, upload the 4 files in `data/sample_resumes/`, and click **Analyze & Rank Candidates**.

To also run the FastAPI backend (optional — the Streamlit app doesn't require it):
```bash
uvicorn app.main:app --reload
```
API docs at `http://localhost:8000/docs`.

## Testing

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```
44 tests covering the resume parser, JD analyzer, candidate extraction, scoring engine, resume improvement, database layer, and FastAPI endpoints — all runnable without any API key or network call, since the scoring/matching logic is deliberately kept separate from the GenAI calls.

## Docker

```bash
docker-compose up --build
```
This starts both the Streamlit UI (`localhost:8501`) and the FastAPI service (`localhost:8000`). To run just one service standalone:
```bash
docker build -t resume-screening-ui .
docker run -p 8501:8501 --env-file .env resume-screening-ui
```

## Deployment

Deployed on **Streamlit Community Cloud** (free tier, connects directly to GitHub):
1. Push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in with GitHub
3. Deploy with main file path: `frontend/streamlit_app.py`

`requirements.txt` is intentionally kept lean (only what the deployed Streamlit app actually imports) so the cloud build finishes quickly — use `requirements-dev.txt` for local development, testing, and the FastAPI/Docker setup, which includes `pytest`, `fastapi`, and `sqlalchemy`.

## API Documentation

With the FastAPI service running (`uvicorn app.main:app --reload`), interactive docs are auto-generated at `/docs`. Key endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| POST | `/api/jobs/analyze` | Parse a job description into structured requirements |
| POST | `/api/resumes/upload` | Upload and parse a single resume |
| POST | `/api/candidates/rank` | Upload multiple resumes + a JD, get ranked results |
| POST | `/api/interview/questions` | Generate interview questions for a candidate |

## Limitations

- Semantic matching uses TF-IDF cosine similarity rather than a trained embedding model — it captures shared vocabulary well but less well captures true paraphrase-level equivalence (e.g. very differently worded descriptions of the same skill). The embedding service is built as a swappable module specifically so this can be upgraded later.
- Skill extraction relies on a curated keyword taxonomy (`app/config/settings.py`) rather than open-ended NLP, so it won't catch skills outside that list.
- Experience-year extraction is regex/heuristic-based and works best when a resume states years explicitly (e.g. "3 years of experience").
- No persistent database yet — results exist only for the current session.

## Future Improvements

- Swap TF-IDF for a true embedding model (OpenAI/Anthropic embeddings + FAISS) — the seam is already built in `embedding_service.py`
- AI-powered resume improvement suggestions (Phase 14)
- Persistent storage of jobs/candidates/analyses (Phase 15)
- FastAPI backend so the same logic can serve a non-Streamlit frontend (Phase 16)
- Bias evaluation on a larger, more diverse sample dataset


## Responsible AI

This system is a **decision-support tool**, not an automated hiring system:

- All rankings require human review before any hiring decision.
- Semantic similarity to a job description does not equal candidate competence.
- Sensitive characteristics (religion, race, ethnicity, political affiliation, health, sexual orientation, etc.) are never used in scoring or ranking.
- The scoring engine is transparent and auditable — weights are centrally configured, not hidden in prompts.
- The system should be evaluated for bias before any real-world use.

## License

MIT (see `LICENSE`, to be added).

## Author

Add your name, GitHub profile, and LinkedIn here.
