# 📄 AI Resume Analyzer

A full-stack web app that analyzes resumes using real NLP/ML techniques — extracting skills, scoring ATS-friendliness, and computing a job-description match score using **TF-IDF + cosine similarity** — built with **React** (frontend) and **Flask** (backend).

---

## ✨ Key Features

- **Resume parsing** — Extracts raw text from PDF, DOCX, or TXT resumes using `pdfplumber` and `python-docx`.
- **Skill extraction engine** — Regex-based matching against a curated database of 100+ technical and soft skills (languages, frameworks, cloud tools, ML/AI terms, soft skills).
- **ATS Friendliness Score** — Rule-based checklist (11 checks): contact info presence, section detection (Experience/Education/Skills/Projects), bullet-point usage, action-verb density, and resume length.
- **Job Description Match Score** — Uses **TF-IDF vectorization + cosine similarity** (scikit-learn) to quantify how closely a resume's content matches a target job description — the same core technique real ATS and recruiting tools use.
- **Skill Gap Analysis** — Compares skills found in the resume vs. the job description and highlights exactly which in-demand skills are missing.
- **Actionable Suggestions** — Auto-generated, rule-driven recommendations (e.g. "add a GitHub link", "use more action verbs", "tailor your resume to the JD").
- **Visual dashboard** — Radial score gauges and skill chips built with Recharts.

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, Axios, Recharts |
| Backend | Python, Flask, Flask-CORS |
| NLP/ML | scikit-learn (TF-IDF, cosine similarity), regex-based skill/entity extraction |
| File parsing | pdfplumber (PDF), python-docx (DOCX) |

## 📂 Project Structure

```
resume-analyzer/
├── backend/
│   ├── app.py             # Flask API (single /api/analyze endpoint)
│   ├── resume_parser.py   # Text extraction + contact/section detection
│   ├── scorer.py          # TF-IDF similarity, ATS scoring, suggestion engine
│   ├── skills_db.py       # Curated skills database
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── App.jsx               # Upload form + results dashboard
    │   └── components/ScoreGauge.jsx
    └── vite.config.js
```

## 🚀 Setup & Run

### Backend
```bash
cd backend
pip install -r requirements.txt
python3 app.py          # runs on http://127.0.0.1:5001
```

### Frontend
```bash
cd frontend
npm install
npm run dev              # runs on http://localhost:5174
```

The frontend proxies `/api` requests to the Flask backend (see `vite.config.js`).

## 📊 How the Scoring Works

1. **ATS Score** (0–100): Percentage of 11 resume-quality checks passed (contact info, sections, formatting, action verbs, length).
2. **JD Match Score** (0–100): Cosine similarity between TF-IDF vectors of the resume text and job description text — captures how well the resume's vocabulary/content aligns with the role.
3. **Overall Score**: 50% ATS Score + 50% JD Match Score (or just the ATS Score if no JD is provided).

## 🗣 How to Explain This in an Interview

> "I built an AI Resume Analyzer that combines rule-based heuristics with an actual NLP technique — TF-IDF vectorization and cosine similarity — to score how well a resume matches a job description. It parses PDF/DOCX resumes, extracts contact info and section structure with regex, builds a skill-gap analysis by comparing extracted skills against the job description, and generates targeted improvement suggestions. The scoring engine is modular, so I could swap TF-IDF for a transformer-based embedding model (e.g. Sentence-BERT) later for better semantic matching."

## 🔮 Possible Extensions (if asked "what would you improve")

- Replace TF-IDF with sentence embeddings (Sentence-BERT / OpenAI embeddings) for semantic (not just lexical) similarity
- Use spaCy NER to extract structured fields (job titles, companies, dates) instead of regex
- Resume formatting analysis (fonts, columns, tables that confuse real ATS parsers)
- Support batch analysis of multiple resumes against one job description, ranked by score
- Store analysis history per user with authentication
