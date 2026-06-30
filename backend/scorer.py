import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from skills_db import SKILLS_DB
from resume_parser import find_contact_info, find_sections, count_action_verbs


def extract_skills(text_lower):
    found = []
    for skill in SKILLS_DB:
        pattern = r"(?<![a-zA-Z0-9+#.])" + re.escape(skill) + r"(?![a-zA-Z0-9+#])"
        if re.search(pattern, text_lower):
            found.append(skill)
    return sorted(set(found))


def compute_similarity(resume_text, jd_text):
    """TF-IDF + cosine similarity between resume and job description."""
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    try:
        vectors = vectorizer.fit_transform([resume_text, jd_text])
        sim = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
        return round(float(sim) * 100, 1)
    except ValueError:
        return 0.0


def compute_ats_score(text):
    text_lower = text.lower()
    word_count = len(text.split())
    contact = find_contact_info(text)
    sections = find_sections(text_lower)
    verb_count = count_action_verbs(text_lower)
    has_bullets = bool(re.search(r"[•▪●‣·-]\s", text)) or "\n-" in text

    checks = {
        "Has email address": contact["has_email"],
        "Has phone number": contact["has_phone"],
        "Has LinkedIn profile": contact["has_linkedin"],
        "Has GitHub/portfolio link": contact["has_github"],
        "Has Experience section": sections["experience"],
        "Has Education section": sections["education"],
        "Has Skills section": sections["skills"],
        "Has Projects section": sections["projects"],
        "Uses bullet points": has_bullets,
        "Uses action verbs (5+)": verb_count >= 5,
        "Appropriate length (200-1000 words)": 200 <= word_count <= 1000,
    }

    passed = sum(1 for v in checks.values() if v)
    ats_score = round((passed / len(checks)) * 100, 1)

    return {
        "ats_score": ats_score,
        "checks": checks,
        "word_count": word_count,
        "action_verb_count": verb_count,
    }


def generate_suggestions(ats_result, matched_skills, missing_skills, similarity_score):
    suggestions = []
    checks = ats_result["checks"]

    if not checks["Has email address"] or not checks["Has phone number"]:
        suggestions.append("Add clear contact information (email and phone number) near the top of your resume.")
    if not checks["Has LinkedIn profile"]:
        suggestions.append("Include a LinkedIn profile link to strengthen your professional presence.")
    if not checks["Has GitHub/portfolio link"]:
        suggestions.append("Add a GitHub or portfolio link, especially important for technical roles.")
    if not checks["Has Projects section"]:
        suggestions.append("Add a dedicated Projects section to showcase practical, hands-on work.")
    if not checks["Uses bullet points"]:
        suggestions.append("Use bullet points instead of paragraphs to describe your experience — it's more ATS and recruiter friendly.")
    if not checks["Uses action verbs (5+)"]:
        suggestions.append("Start bullet points with strong action verbs (e.g. 'Built', 'Led', 'Optimized') instead of passive phrases.")
    if ats_result["word_count"] < 200:
        suggestions.append("Your resume looks too short — add more detail about your experience, skills, and projects.")
    elif ats_result["word_count"] > 1000:
        suggestions.append("Your resume is quite long — try to keep it concise (ideally 1 page for <5 years experience).")

    if missing_skills:
        top_missing = ", ".join(missing_skills[:8])
        suggestions.append(f"Consider adding these relevant skills found in the job description: {top_missing}.")

    if similarity_score < 40:
        suggestions.append("Your resume content has low overlap with the job description — tailor your summary and skills to better match the role.")
    elif similarity_score < 65:
        suggestions.append("Decent match with the job description, but consider mirroring more of its key terminology.")

    if not suggestions:
        suggestions.append("Great job! Your resume covers the key essentials well.")

    return suggestions


def analyze_resume(resume_text, jd_text=""):
    resume_text_clean = resume_text.strip()
    resume_lower = resume_text_clean.lower()

    ats_result = compute_ats_score(resume_text_clean)
    resume_skills = extract_skills(resume_lower)

    jd_skills = []
    similarity_score = None
    missing_skills = []

    if jd_text and jd_text.strip():
        jd_lower = jd_text.lower()
        jd_skills = extract_skills(jd_lower)
        similarity_score = compute_similarity(resume_text_clean, jd_text)
        missing_skills = sorted(set(jd_skills) - set(resume_skills))
        matched_jd_skills = sorted(set(jd_skills) & set(resume_skills))
    else:
        matched_jd_skills = []

    suggestions = generate_suggestions(
        ats_result, resume_skills, missing_skills, similarity_score or 0
    )

    # Overall score: weighted blend of ATS score and JD match (if JD provided)
    if similarity_score is not None:
        overall_score = round(ats_result["ats_score"] * 0.5 + similarity_score * 0.5, 1)
    else:
        overall_score = ats_result["ats_score"]

    return {
        "overall_score": overall_score,
        "ats_score": ats_result["ats_score"],
        "similarity_score": similarity_score,
        "ats_checks": ats_result["checks"],
        "word_count": ats_result["word_count"],
        "action_verb_count": ats_result["action_verb_count"],
        "resume_skills": resume_skills,
        "jd_skills": jd_skills,
        "matched_skills": matched_jd_skills,
        "missing_skills": missing_skills,
        "suggestions": suggestions,
    }
