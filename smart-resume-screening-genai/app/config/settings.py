"""
Central configuration. Scoring weights live here ONLY — never duplicate
them elsewhere in the codebase (per project spec).
"""

from __future__ import annotations

# Must sum to 1.0
SCORING_WEIGHTS = {
    "skills": 0.30,
    "semantic": 0.25,
    "experience": 0.20,
    "projects": 0.10,
    "education": 0.05,
    "certifications": 0.05,
    "responsibilities": 0.05,
}

assert abs(sum(SCORING_WEIGHTS.values()) - 1.0) < 1e-6, "Scoring weights must sum to 1.0"

RECOMMENDATION_THRESHOLDS = {
    "Strong Match": 85,
    "Good Match": 70,
    "Moderate Match": 50,
    "Weak Match": 0,
}

# A compact taxonomy used for rule-based skill extraction (Phase 4/5).
# Not exhaustive — meant to cover common tech-resume vocabulary reliably
# without requiring an LLM call for every resume.
SKILLS_TAXONOMY = [
    # Languages
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Rust", "SQL", "R",
    # Frameworks / libraries
    "Spring Boot", "Django", "Flask", "FastAPI", "React", "Angular", "Vue", "Node.js",
    "Express", ".NET", "Streamlit",
    # Data / ML
    "Pandas", "NumPy", "Scikit-learn", "TensorFlow", "PyTorch", "Keras",
    "Machine Learning", "Deep Learning", "NLP", "Computer Vision",
    # Databases
    "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite", "Oracle", "Cassandra",
    # Cloud / DevOps
    "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Jenkins", "Terraform", "CI/CD",
    "Git", "GitHub", "Linux",
    # Concepts
    "REST APIs", "GraphQL", "Microservices", "Agile", "Scrum",
]

OPENAI_API_KEY_ENV = "OPENAI_API_KEY"
ANTHROPIC_API_KEY_ENV = "ANTHROPIC_API_KEY"
