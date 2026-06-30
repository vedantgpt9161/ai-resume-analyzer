import re
import io
import pdfplumber
from docx import Document


def extract_text_from_pdf(file_stream):
    text = ""
    with pdfplumber.open(file_stream) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def extract_text_from_docx(file_stream):
    doc = Document(file_stream)
    return "\n".join(p.text for p in doc.paragraphs)


def extract_text(filename, file_bytes):
    stream = io.BytesIO(file_bytes)
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return extract_text_from_pdf(stream)
    elif lower.endswith(".docx"):
        return extract_text_from_docx(stream)
    elif lower.endswith(".txt"):
        return file_bytes.decode("utf-8", errors="ignore")
    else:
        raise ValueError("Unsupported file type. Use PDF, DOCX, or TXT.")


def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    return text.strip()


EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}")
LINKEDIN_RE = re.compile(r"linkedin\.com/in/[A-Za-z0-9_\-]+", re.IGNORECASE)
GITHUB_RE = re.compile(r"github\.com/[A-Za-z0-9_\-]+", re.IGNORECASE)

SECTION_KEYWORDS = {
    "experience": ["experience", "work history", "employment", "internship"],
    "education": ["education", "academic", "qualification"],
    "skills": ["skills", "technical skills", "competencies"],
    "projects": ["projects", "personal projects", "academic projects"],
    "summary": ["summary", "objective", "profile"],
    "certifications": ["certification", "certificate", "course"],
}

ACTION_VERBS = [
    "developed", "designed", "built", "created", "implemented", "led", "managed",
    "improved", "optimized", "automated", "launched", "deployed", "analyzed",
    "collaborated", "achieved", "increased", "reduced", "delivered", "architected",
    "spearheaded", "mentored", "coordinated", "streamlined", "engineered",
]


def find_contact_info(text):
    return {
        "has_email": bool(EMAIL_RE.search(text)),
        "has_phone": bool(PHONE_RE.search(text)),
        "has_linkedin": bool(LINKEDIN_RE.search(text)),
        "has_github": bool(GITHUB_RE.search(text)),
    }


def find_sections(text_lower):
    found = {}
    for section, keywords in SECTION_KEYWORDS.items():
        found[section] = any(kw in text_lower for kw in keywords)
    return found


def count_action_verbs(text_lower):
    return sum(text_lower.count(verb) for verb in ACTION_VERBS)
