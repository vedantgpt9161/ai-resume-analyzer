from flask import Flask, request, jsonify
from flask_cors import CORS

from resume_parser import extract_text, clean_text
from scorer import analyze_resume

app = Flask(__name__)
CORS(app)

ALLOWED_EXT = {"pdf", "docx", "txt"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


@app.post("/api/analyze")
def analyze():
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400

    file = request.files["resume"]
    if file.filename == "" or not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type. Use PDF, DOCX, or TXT."}), 400

    jd_text = request.form.get("job_description", "")

    try:
        raw_text = extract_text(file.filename, file.read())
    except Exception as e:
        return jsonify({"error": f"Failed to read file: {str(e)}"}), 400

    text = clean_text(raw_text)
    if len(text.split()) < 20:
        return jsonify({"error": "Could not extract enough text from this resume. Try a different file."}), 400

    result = analyze_resume(text, jd_text)
    return jsonify(result)


@app.get("/")
def index():
    return jsonify({"message": "AI Resume Analyzer API running"})


if __name__ == "__main__":
    app.run(debug=True, port=5001)
