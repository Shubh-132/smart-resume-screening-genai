# Portfolio & Interview Preparation

Materials for using this project in a resume, GitHub profile, LinkedIn, and interviews.

---

## Resume Project Description (2-3 bullet points)

- Built an AI-powered resume screening system that parses PDF/DOCX resumes, analyzes job descriptions, and ranks candidates using semantic similarity and a transparent, weighted scoring engine — reducing manual screening effort while keeping every score fully explainable.
- Designed a modular architecture separating deterministic scoring logic from GenAI-based analysis, enabling 44 automated tests to run without any API key or network dependency.
- Deployed a full-stack solution (Streamlit UI + FastAPI REST API + SQLite persistence) to Streamlit Community Cloud, with Claude (Anthropic API) integration for candidate analysis, interview question generation, and resume improvement suggestions.

## GitHub Description (short paragraph)

An AI-powered recruitment assistant that screens and ranks resumes against a job description using structured information extraction, semantic similarity matching, and LLM-based explainable analysis. Includes a Streamlit dashboard, a FastAPI backend, SQLite persistence, and a fully offline-capable rule-based fallback so the system works with or without an LLM API key.

## LinkedIn Project Description

🔍 **Smart Resume Screening & Candidate Ranking Tool**

I built an end-to-end GenAI application that helps recruiters screen resumes faster and more consistently. It parses resumes and job descriptions, computes a transparent multi-factor match score (skills, semantic similarity, experience, education, and more), and uses Claude to generate human-readable candidate analysis and tailored interview questions — never making the hiring decision itself, only supporting the recruiter's judgment.

Tech: Python · Streamlit · FastAPI · SQLAlchemy · scikit-learn · Anthropic Claude API · pytest

## Interview Explanation (60 seconds)

"I built a resume screening tool that takes a job description and a batch of resumes, and produces a ranked, explainable shortlist. It extracts structured data from both sides — skills, experience, education — using a mix of regex and an LLM, then measures semantic similarity between the resume and JD text so it can recognize matches even when the wording is different. All of that feeds into a transparent weighted scoring engine — the weights are centrally configured, not hidden in a prompt — so every score can be broken down and explained. On top of the score, I use Claude to generate a qualitative explanation and candidate-specific interview questions. The whole thing has a rule-based fallback for every GenAI step, so it still works fully offline with zero API keys — which also means the core scoring logic has 44 automated tests with no network dependency."

## Technical Explanation (3 minutes)

"The architecture is split into clearly separated layers, which was a deliberate design choice. At the base is a resume parser that handles PDF and DOCX, tolerant of missing sections and different formats — it never invents data; anything it can't find is marked 'Not specified.' On top of that sits a candidate-info extractor and a JD analyzer, both using a shared skills taxonomy so both sides of the comparison speak the same vocabulary.

For matching, I use TF-IDF cosine similarity as a semantic proxy — I built it as a swappable module specifically so it can later be replaced with a real embedding model (OpenAI or Anthropic embeddings + FAISS) without touching any calling code.

The scoring engine is pure, deterministic math with centrally configured weights — skills 30%, semantic similarity 25%, experience 20%, and so on down to 100%. It never calls an LLM, which means it's fully unit-testable and auditable — a recruiter or auditor can see exactly why a candidate got the score they did.

GenAI enters at two points: candidate analysis (explaining the score in natural language) and interview question generation. Both check for an ANTHROPIC_API_KEY at runtime — if it's present, they call Claude; if not, they fall back to a rule-based generator built from the same underlying data. This means the app never crashes or degrades ungracefully due to a missing key, and it's also why I could write 44 tests that run in under 3 seconds without any network call.

For delivery, I built both a Streamlit dashboard for direct human use and a FastAPI REST layer with the same underlying services, so the same logic could power a different frontend later. Results can optionally persist to SQLite via SQLAlchemy, architected so swapping to PostgreSQL is just a connection-string change. It's containerized with Docker and deployed on Streamlit Community Cloud."

## Architecture Explanation (component by component)

- **Resume Parser** — extracts raw text + contact info from PDF/DOCX files (pypdf, python-docx)
- **Candidate Extractor** — pulls skills/education/experience from parsed text using a shared skills taxonomy
- **JD Analyzer** — extracts required/preferred skills, experience, and education requirements from job description text
- **Embedding/Similarity Service** — TF-IDF cosine similarity (swappable for a real embedding model)
- **Scoring Engine** — pure deterministic weighted scoring, centrally configured, fully unit-tested
- **GenAI Analysis Service** — Claude-powered candidate explanation with rule-based fallback
- **Interview Service** — candidate-specific interview questions, same LLM + fallback pattern
- **Resume Improvement Service** — ATS/structure feedback on a candidate's own resume, never fabricating qualifications
- **Ranking Engine** — orchestrates the full pipeline and sorts candidates by final score
- **Database Layer** — SQLAlchemy models for jobs/candidates/analyses, SQLite by default
- **FastAPI Layer** — REST endpoints wrapping the same service layer the Streamlit app uses directly
- **Streamlit Dashboard** — the primary human-facing UI: ranking, comparison, interview questions

## 20 Viva Questions (with answers)

1. **Why is this not just a keyword-matching tool?**
   It measures semantic similarity via TF-IDF cosine similarity (upgradeable to real embeddings) rather than requiring exact keyword overlap, so it recognizes differently-worded descriptions of the same skill/experience.

2. **Why did you separate the scoring engine from the GenAI analysis?**
   So the numeric score is deterministic, auditable, and testable without an API key — the LLM only explains the score, it never determines it.

3. **What happens if no API key is configured?**
   Every GenAI-dependent feature (analysis, interview questions, resume improvement) automatically falls back to a rule-based implementation with no crash or degraded UX.

4. **How are the scoring weights configured?**
   Centrally in `app/config/settings.py`, never duplicated elsewhere — a single source of truth enforced by an assertion that they sum to 1.0.

5. **What does the system do if a candidate's experience can't be determined?**
   It's scored as a neutral 50 rather than 0, to avoid unfairly penalizing genuinely unknown information versus zero experience.

6. **How does the parser handle a corrupted or scanned resume?**
   It raises a clear `ResumeParsingError` rather than crashing, and batch parsing isolates failures so one bad file doesn't block the rest.

7. **Why TF-IDF instead of a real embedding model?**
   To keep the app runnable offline with zero API cost/dependency by default, while keeping the embedding logic in a swappable module for a future upgrade.

8. **How would you swap in real embeddings?**
   Replace the internals of `semantic_similarity()` in `embedding_service.py` to call an embedding API and compute cosine similarity on the returned vectors — no other code needs to change.

9. **What does "Not specified" mean in the data model, and why not leave fields blank or guess?**
   It's an explicit signal that information genuinely wasn't found in the source document — the system is designed to never invent data.

10. **How is bias addressed?**
    Sensitive characteristics are never part of any scoring input, and the Responsible AI section documents this as a boundary. The system is explicitly framed as decision support, never automated hiring.

11. **Why does the system never auto-reject or auto-hire?**
    Per design: it's a recruiter decision-support tool. Recommendation labels (Strong/Good/Moderate/Weak Match) are shown, but a human always makes the final call.

12. **What's the difference between required and preferred skills in JD parsing?**
    The analyzer splits the JD text at a "preferred/nice-to-have" marker; skills found only after that marker are classified as preferred, not required.

13. **How is the database designed to support scaling to PostgreSQL later?**
    SQLAlchemy abstracts the SQL dialect — swapping `DATABASE_URL` from a `sqlite://` to a `postgres://` URL is the only change needed.

14. **Why have both a Streamlit app and a FastAPI backend?**
    Streamlit is the primary human-facing UI; FastAPI exposes the same service layer as a REST API so a different frontend or external system could integrate without duplicating logic.

15. **How did you test the scoring engine without an LLM?**
    It's pure math with no external dependency, so it's directly unit-tested with `pytest` — 6 dedicated tests cover perfect candidates, zero-match candidates, missing data, and threshold monotonicity.

16. **What's a limitation you're aware of?**
    TF-IDF captures shared vocabulary but not true paraphrase-level semantic equivalence as well as a trained embedding model would.

17. **How does the resume improvement feature avoid fabricating qualifications?**
    It only comments on structure and presentation (e.g. "add a summary section," "quantify achievements") — it never adds skills or experience the candidate didn't already state, and this is explicitly tested.

18. **What would you add with more time?**
    A real embedding model, persistent job/candidate history via the database (already scaffolded), and bias evaluation on a larger, more diverse resume dataset.

19. **How is the interview question generator personalized per candidate?**
    It uses the candidate's actual matched skills and detected resume sections (e.g. whether a Projects section exists) to select relevant questions from a skill-question bank, rather than generic questions for everyone.

20. **Why does resume parsing extract only email/phone via regex instead of using an LLM for everything?**
    Regex is more reliable, cheaper, and faster for structured patterns like emails/phone numbers — reserving the LLM for genuinely judgment-based extraction keeps costs down and avoids unnecessary API dependency for a solved problem.

## Skills Demonstrated

Python · Generative AI (Claude/Anthropic API) · Prompt Engineering · Semantic Search (TF-IDF/embeddings) · FastAPI · Streamlit · SQLAlchemy/SQLite · REST API design · Pydantic · pytest (44 automated tests) · Docker · Git/GitHub · Cloud Deployment (Streamlit Community Cloud) · Responsible AI design
