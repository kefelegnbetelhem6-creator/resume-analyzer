import React from 'react'

export default function SavedJobsModal({
  isOpen,
  onClose,
  savedJobs = [],
  onRemoveJob,
}) {
  if (!isOpen) return null

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="saved-modal" onClick={(e) => e.stopPropagation()}>
        <div className="saved-modal-header">
          <div className="saved-header-left">
            <span className="saved-badge">Saved Roles ({savedJobs.length})</span>
            <h2>Saved Opportunities</h2>
            <p>Your bookmarked roles and personalized skill requirements.</p>
          </div>
          <button className="modal-close-btn" onClick={onClose} aria-label="Close modal">
            ✕
          </button>
        </div>

        <div className="saved-jobs-content">
          {savedJobs.length === 0 ? (
            <div className="saved-empty-state">
              <div className="saved-empty-icon">📁</div>
              <h3>No saved jobs yet</h3>
              <p>
                When you run an ATS analysis, click the <strong>Save</strong> button on any job card
                to bookmark it here and review your missing skills anytime.
              </p>
              <button type="button" className="cute-primary-btn" onClick={onClose}>
                Explore Recommended Jobs
              </button>
            </div>
          ) : (
            <div className="saved-jobs-grid">
              {savedJobs.map((job, idx) => {
                const matchVal = Number(job.similarity_score ?? job.match_score ?? 0).toFixed(1)
                return (
                  <div className="saved-job-card" key={job.job_id || job.title || idx}>
                    <div className="saved-card-top">
                      <div>
                        <div className="saved-meta-row">
                          <span className="saved-company">{job.company}</span>
                          <span>•</span>
                          <span className="saved-location">{job.location || 'Remote'}</span>
                        </div>
                        <h4 className="saved-title">{job.title}</h4>
                      </div>
                      <button
                        type="button"
                        className="saved-remove-btn"
                        onClick={() => onRemoveJob(job)}
                        title="Remove from saved roles"
                      >
                        Remove
                      </button>
                    </div>

                    <div className="saved-pill-row">
                      <span className="cute-tag tag-type">{job.work_type || 'Remote'}</span>
                      {job.salary_range && (
                        <span className="cute-tag tag-salary">{job.salary_range}</span>
                      )}
                      <span className="cute-tag tag-match">{matchVal}% Fit</span>
                    </div>

                    {job.missing_skills && job.missing_skills.length > 0 && (
                      <div className="saved-gap-hint">
                        <small>Skills to learn:</small>
                        <div className="pills-wrap-mini">
                          {job.missing_skills.slice(0, 4).map((s) => (
                            <span className="pill-missing-mini" key={s}>
                              +{s}
                            </span>
                          ))}
                          {job.missing_skills.length > 4 && (
                            <span className="pill-more">+{job.missing_skills.length - 4} more</span>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
