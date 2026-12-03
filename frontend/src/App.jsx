import { useState, useEffect } from 'react'
import './App.css'
import LoginPage from './components/LoginPage'
import AuthModal from './components/AuthModal'
import SavedJobsModal from './components/SavedJobsModal'

function App() {
  const [resumeText, setResumeText] = useState('')
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [filterType, setFilterType] = useState('all')
  const [currentPage, setCurrentPage] = useState('input') // 'input' | 'results'

  // Theme: 'blossom' (light mode) or 'starlight' (dark mode)
  const [theme, setTheme] = useState(() => {
    return localStorage.getItem('cute_theme') || 'blossom'
  })

  // User Auth State
  const [user, setUser] = useState(() => {
    const hasSession = sessionStorage.getItem('mochi_active_session')
    if (!hasSession) return null
    try {
      const stored = localStorage.getItem('cute_user')
      return stored ? JSON.parse(stored) : null
    } catch {
      return null
    }
  })
  const [token, setToken] = useState(() => {
    const hasSession = sessionStorage.getItem('mochi_active_session')
    return hasSession ? localStorage.getItem('cute_token') || '' : ''
  })

  // Modals & Panels
  const [isAuthOpen, setIsAuthOpen] = useState(false)
  const [isSavedJobsOpen, setIsSavedJobsOpen] = useState(false)
  const [userDropdownOpen, setUserDropdownOpen] = useState(false)
  const [toastMessage, setToastMessage] = useState('')

  // Saved Jobs Wishlist
  const [savedJobs, setSavedJobs] = useState(() => {
    try {
      const stored = localStorage.getItem('cute_saved_jobs')
      return stored ? JSON.parse(stored) : []
    } catch {
      return []
    }
  })

  // Sync saved jobs with backend when token is available
  useEffect(() => {
    if (!token) return

    let isMounted = true
    async function fetchSavedJobs() {
      try {
        const res = await fetch('http://127.0.0.1:8000/api/user/saved-jobs', {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        })
        if (!res.ok) return
        const data = await res.json()
        if (isMounted && Array.isArray(data.saved_jobs)) {
          setSavedJobs(data.saved_jobs)
          localStorage.setItem('cute_saved_jobs', JSON.stringify(data.saved_jobs))
        }
      } catch (err) {
        console.warn('Could not sync saved jobs from server:', err)
      }
    }

    fetchSavedJobs()
    return () => {
      isMounted = false
    }
  }, [token])

  function showToast(msg) {
    setToastMessage(msg)
    setTimeout(() => setToastMessage(''), 3200)
  }

  function handleBackToInput() {
    setCurrentPage('input')
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  // Toggle theme
  function toggleTheme() {
    const nextTheme = theme === 'blossom' ? 'starlight' : 'blossom'
    setTheme(nextTheme)
    localStorage.setItem('cute_theme', nextTheme)
    showToast(nextTheme === 'blossom' ? 'Switched to Light Mode' : 'Switched to Dark Mode')
  }

  function handleAuthSuccess(newUser, newToken) {
    sessionStorage.setItem('mochi_active_session', 'true')
    localStorage.setItem('cute_token', newToken)
    localStorage.setItem('cute_user', JSON.stringify(newUser))
    setUser(newUser)
    setToken(newToken)
    setIsAuthOpen(false)
    showToast(`Welcome, ${newUser.name}!`)
  }

  function handleLogout() {
    sessionStorage.removeItem('mochi_active_session')
    localStorage.removeItem('cute_token')
    localStorage.removeItem('cute_user')
    localStorage.removeItem('cute_saved_jobs')
    setUser(null)
    setToken('')
    setSavedJobs([])
    setUserDropdownOpen(false)
    setIsAuthOpen(false)
    setIsSavedJobsOpen(false)
    setCurrentPage('input')
    showToast('Logged out successfully.')
  }

  async function handleToggleSaveJob(job) {
    if (!token) {
      showToast('Please sign in to save jobs!')
      setIsAuthOpen(true)
      return
    }

    const isAlreadySaved = savedJobs.some(
      (s) => String(s.job_id || s.title) === String(job.job_id || job.title)
    )

    const payload = {
      job_id: job.job_id || job.title,
      title: job.title || 'Job Opportunity',
      company: job.company || 'Tech Employer',
      location: job.location || 'Remote',
      work_type: job.work_type || 'Remote',
      salary_range: job.salary_range || null,
      similarity_score: Number(job.similarity_score ?? job.match_score ?? 0),
      description: job.description || '',
      required_skills: job.required_skills || [],
      matched_skills: job.matched_skills || [],
      missing_skills: job.missing_skills || [],
    }

    try {
      const res = await fetch('http://127.0.0.1:8000/api/user/saved-jobs', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(payload),
      })

      if (res.ok) {
        const data = await res.json()
        const newSaved = data.saved_jobs || []
        setSavedJobs(newSaved)
        localStorage.setItem('cute_saved_jobs', JSON.stringify(newSaved))
        showToast(data.message || (isAlreadySaved ? 'Job removed from saved list' : 'Job saved successfully'))
        return
      }
    } catch {
      // Local fallback if backend network fails
    }

    let updated
    if (isAlreadySaved) {
      updated = savedJobs.filter(
        (s) => String(s.job_id || s.title) !== String(job.job_id || job.title)
      )
      showToast(`Removed '${job.title}' from saved jobs`)
    } else {
      updated = [payload, ...savedJobs]
      showToast(`Saved '${job.title}' to your saved jobs`)
    }
    setSavedJobs(updated)
    localStorage.setItem('cute_saved_jobs', JSON.stringify(updated))
  }

  async function analyzeResume(event) {
    if (event) event.preventDefault()
    setError('')
    setResult(null)

    if (!file && !resumeText.trim()) {
      setError('Please upload your resume PDF or paste your resume text.')
      return
    }

    setLoading(true)

    try {
      let response

      if (file) {
        const formData = new FormData()
        formData.append('file', file)

        response = await fetch('http://127.0.0.1:8000/api/analyze-resume', {
          method: 'POST',
          body: formData,
        })
      } else {
        response = await fetch('http://127.0.0.1:8000/api/recommendations', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ resume_text: resumeText, top_n: 8 }),
        })
      }

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to analyze the resume.')
      }

      setResult(data)
      setCurrentPage('results')
      window.scrollTo({ top: 0, behavior: 'smooth' })
      showToast('Analysis complete! Opening your results page.')
    } catch (err) {
      setError(
        'Could not connect to the backend. Make sure FastAPI is running at http://127.0.0.1:8000. ' +
          (err.message || '')
      )
    } finally {
      setLoading(false)
    }
  }

  const allJobs = result?.recommendations || []
  const filteredJobs = allJobs.filter((job) => {
    if (filterType === 'remote') {
      return job.work_type?.toLowerCase() === 'remote'
    }
    return true
  })

  const analysis = result?.resume_analysis
  const ats = analysis?.ats

  const formatList = (items) => {
    if (!items) return 'Not found'
    if (Array.isArray(items)) {
      return items.length > 0 ? items.join(', ') : 'Not found'
    }
    return String(items).trim() || 'Not found'
  }

  return (
    <div className={`app theme-${theme}`}>
      {/* Floating Toast Notification */}
      {toastMessage && (
        <div className="cute-toast animate-slide-up">
          <span>{toastMessage}</span>
        </div>
      )}

      {!user ? (
        <LoginPage
          onAuthSuccess={handleAuthSuccess}
          theme={theme}
          toggleTheme={toggleTheme}
        />
      ) : (
        <>
          {/* Top Navigation Bar */}
          <header className="navbar">
            <a
              className="brand"
              href="#"
              onClick={(e) => {
                e.preventDefault()
                handleBackToInput()
              }}
              title="ResumeMatch Home"
            >
              <span className="brand-icon">📄</span>
              <span className="brand-text">ResumeMatch</span>
            </a>

            <div className="nav-badges">
              <button
                type="button"
                className={`nav-tab-pill ${currentPage === 'input' ? 'active' : ''}`}
                onClick={handleBackToInput}
              >
                Resume Upload
              </button>
              {result && (
                <button
                  type="button"
                  className={`nav-tab-pill ${currentPage === 'results' ? 'active' : ''}`}
                  onClick={() => {
                    setCurrentPage('results')
                    window.scrollTo({ top: 0, behavior: 'smooth' })
                  }}
                >
                  Results &amp; Matches
                </button>
              )}
            </div>

            <div className="nav-actions">
              {/* Saved Jobs Wishlist Button */}
              <button
                type="button"
                className="nav-wishlist-btn"
                onClick={() => setIsSavedJobsOpen(true)}
                title="View your saved jobs"
              >
                <span>Saved Jobs</span>
                <span className="wishlist-counter">{savedJobs.length}</span>
              </button>

              {/* User Profile / Menu */}
              <div className="user-profile-menu">
                <button
                  type="button"
                  className="user-pill-btn"
                  onClick={() => setUserDropdownOpen(!userDropdownOpen)}
                >
                  <span className="user-avatar">{user.avatar || '👤'}</span>
                  <span className="user-name">{user.name}</span>
                  <span className="user-caret">▼</span>
                </button>

                {userDropdownOpen && (
                  <div className="user-dropdown-panel animate-scale-in">
                    <div className="dropdown-user-info">
                      <span className="dropdown-avatar">{user.avatar || '👤'}</span>
                      <div>
                        <strong>{user.name}</strong>
                        <small>{user.email}</small>
                      </div>
                    </div>
                    <div className="dropdown-divider" />
                    <button
                      type="button"
                      className="dropdown-item"
                      onClick={() => {
                        setIsSavedJobsOpen(true)
                        setUserDropdownOpen(false)
                      }}
                    >
                      Saved Jobs ({savedJobs.length})
                    </button>
                    <button
                      type="button"
                      className="dropdown-item"
                      onClick={toggleTheme}
                    >
                      {theme === 'blossom' ? '🌙 Dark Mode' : '☀️ Light Mode'}
                    </button>
                    <div className="dropdown-divider" />
                    <button type="button" className="dropdown-item logout" onClick={handleLogout}>
                      Log Out
                    </button>
                  </div>
                )}
              </div>
            </div>
          </header>

      <main>
        {currentPage === 'input' || !result ? (
          <div className="input-page-view animate-fade-in">
            {result && (
              <div className="has-results-banner animate-slide-up">
                <div className="has-results-info">
                  <span className="banner-icon">✓</span>
                  <div>
                    <strong>Active Analysis Results Available</strong>
                    <span>
                      ATS Score: {ats?.score ?? 'N/A'}/100 · {filteredJobs.length} Matched Roles
                    </span>
                  </div>
                </div>
                <button
                  type="button"
                  className="view-results-banner-btn"
                  onClick={() => {
                    setCurrentPage('results')
                    window.scrollTo({ top: 0, behavior: 'smooth' })
                  }}
                >
                  View Results →
                </button>
              </div>
            )}

            {/* Hero Section */}
            <section className="hero">
              <div className="hero-badge animate-pulse-gentle">
                Automated Resume Screening &amp; Job Match System
              </div>
              <h1 className="hero-title">
                ATS Resume Analyzer &amp; Job Matcher
              </h1>
              <p className="hero-subtitle">
                Analyze your resume's ATS compatibility score, identify key technical skill gaps, and explore relevant job openings matched to your qualifications.
              </p>
            </section>

            {/* Resume Input Portal Card */}
            <section className="analyzer-card">
              <div className="card-heading">
                <div className="heading-left">
                  <span className="section-label-cute">RESUME EVALUATION</span>
                  <h2>Upload or Paste Your Resume</h2>
                  <p>
                    Upload your resume in PDF format or paste the plain text below to calculate your ATS score and get matched jobs.
                  </p>
                </div>
              </div>

              <form onSubmit={analyzeResume}>
                <label className={`upload-area-cute ${file ? 'has-file' : ''}`}>
                  <span className="upload-symbol-cute">{file ? '📄' : '☁️'}</span>
                  <strong>{file ? file.name : 'Choose your resume PDF'}</strong>
                  <span>
                    {file
                      ? 'PDF selected! Click to pick another file'
                      : 'Click or drop PDF here · Up to 5 MB supported'}
                  </span>
                  <input
                    type="file"
                    accept=".pdf,application/pdf"
                    onChange={(event) => {
                      setFile(event.target.files?.[0] || null)
                      setError('')
                    }}
                  />
                </label>

                <div className="separator-cute">
                  <span>OR PASTE RESUME TEXT</span>
                </div>

                <label className="field-label-cute" htmlFor="resumeText">
                  Resume Text Content
                </label>
                <textarea
                  id="resumeText"
                  className="cute-textarea"
                  value={resumeText}
                  onChange={(event) => {
                    setResumeText(event.target.value)
                    if (event.target.value) setFile(null)
                  }}
                  placeholder="Paste your resume here (Summary, Technical Skills, Experience, Education)..."
                  rows={7}
                />

                <button className="analyze-button-cute" type="submit" disabled={loading}>
                  {loading ? (
                    <span className="btn-loading">
                      <span className="cute-spinner" /> Analyzing resume & matching jobs...
                    </span>
                  ) : (
                    'Analyze Resume & Match Jobs'
                  )}
                </button>
              </form>

              {error && <div className="error-message-cute">{error}</div>}
            </section>
          </div>
        ) : (
          <section className="results-page-view animate-fade-in">
            {/* Top Navigation Bar on Results Page */}
            <div className="results-page-nav-header">
              <button
                type="button"
                className="back-to-input-btn"
                onClick={handleBackToInput}
                title="Return to resume upload form"
              >
                <span className="back-arrow">←</span> Back to Resume Upload
              </button>

              <div className="results-status-badge">
                <span className="status-dot-pulse" /> Analysis Complete
              </div>
            </div>

            {/* Results Header */}
            <div className="results-hero-header">
              <div className="hero-badge animate-pulse-gentle">
                Evaluation Summary &amp; Recommendations
              </div>
              <h1 className="results-hero-title">Resume Analysis &amp; Job Matches</h1>
              <p className="results-hero-subtitle">
                Review your ATS compatibility score, technical skill gaps, and personalized job matches.
              </p>
            </div>

            {/* ATS Score Dashboard */}
            {ats && (
              <div className="ats-dashboard-cute">
                <div className="ats-header-cute">
                  <div className="ats-score-display-cute">
                    <div
                      className={`score-circle-cute ${
                        ats.score >= 80 ? 'score-high' : ats.score >= 60 ? 'score-mid' : 'score-low'
                      }`}
                    >
                      <span className="score-num-cute">{ats.score}</span>
                      <span className="score-label-cute">/ 100</span>
                    </div>

                    <div className="ats-title-box-cute">
                      <div className="ats-tag-row-cute">
                        <span className="section-label-cute">ATS READINESS</span>
                        <span
                          className={`rating-badge-cute badge-${
                            ats.score >= 80 ? 'high' : ats.score >= 60 ? 'mid' : 'low'
                          }`}
                        >
                          {ats.rating}
                        </span>
                      </div>
                      <h3>Applicant Tracking System Score</h3>
                      <p>{ats.summary}</p>
                    </div>
                  </div>
                </div>

                {/* Score Breakdown Bars */}
                {ats.breakdown && (
                  <div className="ats-breakdown-grid-cute">
                    {Object.entries(ats.breakdown).map(([key, item]) => {
                      const pct = Math.round((item.score / item.max) * 100)
                      return (
                        <div className="breakdown-card-cute" key={key}>
                          <div className="breakdown-header-cute">
                            <span className="breakdown-title-cute">{item.label}</span>
                            <span className="breakdown-score-cute">
                              {item.score}/{item.max}
                            </span>
                          </div>
                          <div className="progress-track-cute">
                            <div
                              className={`progress-fill-cute ${
                                pct >= 80 ? 'fill-green' : pct >= 50 ? 'fill-purple' : 'fill-pink'
                              }`}
                              style={{ width: `${pct}%` }}
                            />
                          </div>
                        </div>
                      )
                    })}
                  </div>
                )}

                {/* Actionable Suggestions */}
                {ats.suggestions && ats.suggestions.length > 0 && (
                  <div className="ats-suggestions-box-cute">
                    <h4>Top ATS Recommendations ({ats.suggestions.length})</h4>
                    <ul className="suggestions-list-cute">
                      {ats.suggestions.map((suggestion, idx) => (
                        <li key={idx}>
                          <span className="tip-bullet-cute">•</span>
                          <span>{suggestion}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {/* Candidate Overview Card */}
            {analysis && (
              <div className="candidate-card-cute">
                <div className="candidate-header-row">
                  <div>
                    <span className="section-label-cute">PROFILE DIGEST</span>
                    <h3>Candidate Skills & Contact Overview</h3>
                  </div>
                  <span className="skills-count-badge-cute">
                    {analysis.skills?.length || 0} Skills Detected
                  </span>
                </div>

                <div className="profile-details-grid-cute">
                         {analysis.predicted_category && (
                    <div className="profile-detail-item-cute">
                      <span className="detail-label-cute">AI Predicted Category (ML model)</span>
                      <strong>
                        {analysis.predicted_category.label} ({analysis.predicted_category.confidence}%)
                      </strong>
                    </div>
                  )}
                  <div className="profile-detail-item-cute">
                    <span className="detail-label-cute">Email</span>
                    <strong>{analysis.email || 'Not detected'}</strong>
                  </div>
                  <div className="profile-detail-item-cute">
                    <span className="detail-label-cute">Phone</span>
                    <strong>{analysis.phone || 'Not detected'}</strong>
                  </div>
                  <div className="profile-detail-item-cute">
                    <span className="detail-label-cute">Social / Portfolio</span>
                    <div className="links-row-cute">
                      {analysis.links?.github && (
                        <a
                          href={`https://${analysis.links.github.replace(/^https?:\/\//, '')}`}
                          target="_blank"
                          rel="noreferrer"
                          className="social-pill-cute"
                        >
                          GitHub ↗
                        </a>
                      )}
                      {analysis.links?.linkedin && (
                        <a
                          href={`https://${analysis.links.linkedin.replace(/^https?:\/\//, '')}`}
                          target="_blank"
                          rel="noreferrer"
                          className="social-pill-cute"
                        >
                          LinkedIn ↗
                        </a>
                      )}
                      {!analysis.links?.github && !analysis.links?.linkedin && (
                        <span className="no-link-cute">No links detected</span>
                      )}
                    </div>
                  </div>
                </div>

                <div className="profile-subsections-cute">
                  <p>
                    <strong>Education:</strong> {formatList(analysis.education)}
                  </p>
                  <p>
                    <strong>Experience:</strong>{' '}
                    {formatList(analysis.experience || analysis.experience_sections)}
                  </p>
                  <div className="skills-pill-group-cute">
                    <strong>Detected Skills:</strong>
                    {analysis.skills && analysis.skills.length > 0 ? (
                      <div className="pills-wrap-cute">
                        {analysis.skills.map((skill) => (
                          <span className="skill-pill-user-cute" key={skill}>
                            {skill}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <span className="muted-text">No technical skills detected yet.</span>
                    )}
                  </div>
                </div>
              </div>
            )}

            {/* Job Recommendations Section */}
            <div className="jobs-header-row-cute">
              <div>
                <span className="section-label-cute">JOB RECOMMENDATIONS</span>
                <h2>Recommended Roles for You ({filteredJobs.length})</h2>
                <p className="results-intro-cute">
                  Ranked by semantic match and skill overlap.
                </p>
              </div>

              <div className="filter-button-group-cute">
                <button
                  type="button"
                  className={`filter-btn-cute ${filterType === 'all' ? 'active' : ''}`}
                  onClick={() => setFilterType('all')}
                >
                  All Roles ({allJobs.length})
                </button>
                <button
                  type="button"
                  className={`filter-btn-cute ${filterType === 'remote' ? 'active' : ''}`}
                  onClick={() => setFilterType('remote')}
                >
                  Remote Only
                </button>
              </div>
            </div>

            <div className="jobs-list-cute">
              {filteredJobs.length > 0 ? (
                filteredJobs.map((job, index) => {
                  const matchScore = Number(job.similarity_score ?? job.match_score ?? 0).toFixed(1)
                  const matched = job.matched_skills || []
                  const missing = job.missing_skills || []
                  const isSaved = savedJobs.some(
                    (s) => String(s.job_id || s.title) === String(job.job_id || job.title)
                  )

                  return (
                    <article className="job-card-cute" key={job.job_id || job.title || index}>
                      <div className="job-card-top-cute">
                        <div className="job-header-left-cute">
                          <div className="company-badge-cute">
                            {(job.company || 'T')[0]}
                          </div>
                          <div>
                            <div className="job-meta-row-cute">
                              <span className="company-name-cute">{job.company || 'Tech Employer'}</span>
                              <span className="meta-separator">•</span>
                              <span className="job-location-cute">{job.location || 'Remote'}</span>
                            </div>
                            <h3 className="job-card-title-cute">{job.title || 'Job Opportunity'}</h3>
                          </div>
                        </div>

                        {/* Match Score Badge & Save Button */}
                        <div className="job-header-right-cute">
                          <button
                            type="button"
                            className={`favorite-heart-btn ${isSaved ? 'is-saved' : ''}`}
                            onClick={() => handleToggleSaveJob(job)}
                            title={isSaved ? 'Remove from saved jobs' : 'Save this job'}
                          >
                            <span className="heart-symbol">{isSaved ? '✓' : '🔖'}</span>
                            <span>{isSaved ? 'Saved' : 'Save'}</span>
                          </button>
                          <span className="clean-match-pill">{matchScore}% Match</span>
                        </div>
                      </div>

                      <div className="job-tags-row-cute">
                        <span className="tag-pill-cute tag-worktype">{job.work_type || 'Remote'}</span>
                        <span className="tag-pill-cute tag-level">{job.experience_level || 'Mid-Level'}</span>
                        {job.salary_range && (
                          <span className="tag-pill-cute tag-salary">{job.salary_range}</span>
                        )}
                      </div>

                      <p className="job-card-desc-cute">{job.description}</p>

                      {/* Skill Gap Analysis Box */}
                      <div className="skill-gap-container-cute">
                        <div className="gap-column-cute">
                          <div className="gap-col-header-cute">
                            <span className="indicator-matched-cute">✓</span>
                            <strong>Matched Skills ({matched.length})</strong>
                          </div>
                          <div className="pills-wrap-cute">
                            {matched.length > 0 ? (
                              matched.map((s) => (
                                <span className="pill-skill-cute pill-matched-cute" key={s}>
                                  ✓ {s}
                                </span>
                              ))
                            ) : (
                              <span className="gap-none-text">No direct skill matches yet</span>
                            )}
                          </div>
                        </div>

                        <div className="gap-column-cute">
                          <div className="gap-col-header-cute">
                            <span className="indicator-missing-cute">+</span>
                            <strong>Skills to Learn ({missing.length})</strong>
                          </div>
                          <div className="pills-wrap-cute">
                            {missing.length > 0 ? (
                              missing.map((s) => (
                                <span className="pill-skill-cute pill-missing-cute" key={s}>
                                  + {s}
                                </span>
                              ))
                            ) : (
                              <span className="gap-all-matched-cute">All required skills matched for this role.</span>
                            )}
                          </div>
                        </div>
                      </div>

                      <div className="job-card-footer-cute">
                        <div className="match-bar-wrap-cute">
                          <div className="match-bar-header-cute">
                            <span className="match-bar-title-cute">Overall Job Compatibility</span>
                            <span className="match-bar-val-cute">{matchScore}% Fit</span>
                          </div>
                          <div className="progress-track-cute">
                            <div
                              className="progress-fill-cute fill-purple"
                              style={{ width: `${Math.min(100, Math.max(10, matchScore))}%` }}
                            />
                          </div>
                        </div>
                      </div>
                    </article>
                  )
                })
              ) : (
                <div className="empty-jobs-card-cute">
                  <p>No jobs found matching the selected filter. Try switching to "All Roles".</p>
                </div>
              )}
            </div>

            {/* Bottom Return Action */}
            <div className="results-bottom-actions">
              <button
                type="button"
                className="back-to-input-large-btn"
                onClick={handleBackToInput}
              >
                ← Upload or Analyze Another Resume
              </button>
            </div>
          </section>
        )}
      </main>

      {/* Saved Jobs Wishlist Modal */}
      <SavedJobsModal
        isOpen={isSavedJobsOpen}
        onClose={() => setIsSavedJobsOpen(false)}
        savedJobs={savedJobs}
        onRemoveJob={handleToggleSaveJob}
      />

      {/* Auth Modal (Login / Register) */}
      <AuthModal
        isOpen={isAuthOpen}
        onClose={() => setIsAuthOpen(false)}
        onAuthSuccess={handleAuthSuccess}
      />

      {/* Footer */}
      <footer className="footer-cute">
        <div className="footer-content">
          <div className="footer-brand">
            <span>ResumeMatch</span> · Automated Resume Screening &amp; Job Recommendation System
          </div>
          <div className="footer-sub">
            ATS Scoring · Semantic Skill Matching · Career Opportunity Analysis
          </div>
        </div>
      </footer>
    </>
  )}
    </div>
  )
}

export default App
