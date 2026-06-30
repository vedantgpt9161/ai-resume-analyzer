import { useState, useRef } from 'react'
import axios from 'axios'
import ScoreGauge from './components/ScoreGauge'

export default function App() {
  const [file, setFile] = useState(null)
  const [jobDescription, setJobDescription] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const fileInputRef = useRef(null)

  const handleFileChange = (e) => {
    const f = e.target.files[0]
    if (f) setFile(f)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    const f = e.dataTransfer.files[0]
    if (f) setFile(f)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!file) {
      setError('Please upload a resume file first.')
      return
    }
    setError('')
    setLoading(true)
    setResult(null)

    const formData = new FormData()
    formData.append('resume', file)
    formData.append('job_description', jobDescription)

    try {
      const res = await axios.post('/api/analyze', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      setResult(res.data)
    } catch (err) {
      setError(err.response?.data?.error || 'Something went wrong while analyzing the resume.')
    } finally {
      setLoading(false)
    }
  }

  const reset = () => {
    setFile(null)
    setJobDescription('')
    setResult(null)
    setError('')
  }

  return (
    <div>
      <div className="app-header">
        <h1>📄 AI Resume Analyzer</h1>
        <p>Upload your resume to get an ATS score, skill-match analysis, and improvement suggestions</p>
      </div>

      <div className="container">
        {!result && (
          <div className="upload-card">
            {error && <div className="error-msg">{error}</div>}
            <form onSubmit={handleSubmit}>
              <div
                className={`dropzone ${file ? 'has-file' : ''}`}
                onClick={() => fileInputRef.current.click()}
                onDrop={handleDrop}
                onDragOver={(e) => e.preventDefault()}
              >
                <div className="icon">{file ? '✅' : '📤'}</div>
                {file
                  ? <div className="filename">{file.name}</div>
                  : <div>Click or drag your resume here (PDF, DOCX, or TXT)</div>}
                <input
                  type="file"
                  ref={fileInputRef}
                  accept=".pdf,.docx,.txt"
                  style={{ display: 'none' }}
                  onChange={handleFileChange}
                />
              </div>

              <div className="form-group">
                <label>Job Description (optional, but recommended for match scoring)</label>
                <textarea
                  rows={6}
                  placeholder="Paste the job description here to get a skill-match score..."
                  value={jobDescription}
                  onChange={(e) => setJobDescription(e.target.value)}
                />
              </div>

              <button className="btn btn-primary" disabled={loading}>
                {loading ? 'Analyzing...' : 'Analyze Resume'}
              </button>
            </form>
          </div>
        )}

        {loading && (
          <div className="loading-state">
            <div className="spinner"></div>
            Analyzing your resume...
          </div>
        )}

        {result && (
          <Results result={result} onReset={reset} />
        )}
      </div>
    </div>
  )
}

function Results({ result, onReset }) {
  return (
    <div>
      <div className="score-grid">
        <div className="score-card">
          <ScoreGauge score={result.overall_score} label="Overall Score" />
        </div>
        <div className="score-card">
          <ScoreGauge score={result.ats_score} label="ATS Friendliness" />
        </div>
        <div className="score-card">
          {result.similarity_score !== null ? (
            <ScoreGauge score={result.similarity_score} label="JD Match" />
          ) : (
            <div style={{ padding: '30px 10px', color: 'var(--muted)', fontSize: 13.5 }}>
              Paste a job description next time to see your JD Match score.
            </div>
          )}
        </div>
      </div>

      <div className="card">
        <h3>✅ ATS Checklist</h3>
        <ul className="check-list">
          {Object.entries(result.ats_checks).map(([label, passed]) => (
            <li key={label}>
              <span className={passed ? 'check-pass' : 'check-fail'}>{passed ? '✔' : '✘'}</span>
              {label}
            </li>
          ))}
        </ul>
        <p style={{ color: 'var(--muted)', fontSize: 13, marginTop: 14, marginBottom: 0 }}>
          {result.word_count} words · {result.action_verb_count} action verbs detected
        </p>
      </div>

      <div className="card">
        <h3>🛠 Skills Found in Resume</h3>
        <div className="chip-list">
          {result.resume_skills.length === 0 && <span style={{ color: 'var(--muted)' }}>No recognized skills found.</span>}
          {result.resume_skills.map(skill => (
            <span key={skill} className="chip chip-neutral">{skill}</span>
          ))}
        </div>
      </div>

      {result.jd_skills.length > 0 && (
        <div className="card">
          <h3>🎯 Job Description Match</h3>
          <p style={{ fontSize: 13.5, color: 'var(--muted)', marginTop: 0 }}>
            Matched skills (green) vs missing skills (red) compared to the job description.
          </p>
          <div className="chip-list">
            {result.matched_skills.map(skill => (
              <span key={skill} className="chip chip-matched">✔ {skill}</span>
            ))}
            {result.missing_skills.map(skill => (
              <span key={skill} className="chip chip-missing">✘ {skill}</span>
            ))}
          </div>
        </div>
      )}

      <div className="card">
        <h3>💡 Suggestions to Improve</h3>
        <ul className="suggestion-list">
          {result.suggestions.map((s, i) => <li key={i}>{s}</li>)}
        </ul>
      </div>

      <button className="btn btn-outline" onClick={onReset} style={{ width: '100%', marginBottom: 30 }}>
        Analyze Another Resume
      </button>
    </div>
  )
}
