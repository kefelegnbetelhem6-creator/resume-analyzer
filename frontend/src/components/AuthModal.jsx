import React, { useState } from 'react'

const AVATARS = [
  { emoji: '🐱', label: 'Mochi Cat' },
  { emoji: '🐰', label: 'Fluffy Bunny' },
  { emoji: '🐶', label: 'Sunny Pup' },
  { emoji: '🦊', label: 'Clever Fox' },
  { emoji: '🐼', label: 'Cozy Panda' },
  { emoji: '🐻', label: 'Honey Bear' },
  { emoji: '🦄', label: 'Starlight Unicorn' },
  { emoji: '🐧', label: 'Chilly Penguin' },
]

export default function AuthModal({ isOpen, onClose, onAuthSuccess }) {
  const [mode, setMode] = useState('login') // 'login' | 'register'
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
  const [avatar, setAvatar] = useState('👤')
  const [bio, setBio] = useState('Software Engineer')
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [successMsg, setSuccessMsg] = useState('')

  if (!isOpen) return null

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setSuccessMsg('')
    setLoading(true)

    const endpoint = mode === 'login' ? '/api/auth/login' : '/api/auth/register'
    const payload =
      mode === 'login'
        ? { email, password }
        : { name: name.trim() || 'Cute Candidate', email, password, avatar, bio }

    try {
      const res = await fetch(`http://127.0.0.1:8000${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      const data = await res.json()

      if (!res.ok) {
        throw new Error(data.detail || 'Authentication failed. Please check your details.')
      }

      if (mode === 'register') {
        setSuccessMsg('Account created successfully! Please sign in with your credentials.')
        setMode('login')
        setPassword('')
        return
      }

      localStorage.setItem('cute_token', data.token)
      localStorage.setItem('cute_user', JSON.stringify(data.user))
      setSuccessMsg(data.message || 'Success! Welcome aboard!')

      setTimeout(() => {
        onAuthSuccess(data.user, data.token)
        onClose()
      }, 750)
    } catch (err) {
      setError(err.message || 'Unable to connect to the backend server.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="auth-modal" onClick={(e) => e.stopPropagation()}>
        <button className="modal-close-btn" onClick={onClose} aria-label="Close modal">
          ✕
        </button>

        {/* Cute Mascot Top */}
        <div className="auth-mascot-header">
          <div className="auth-mascot-icon animate-bounce-soft">
            {mode === 'login' ? '🔑' : avatar}
          </div>
          <h3>{mode === 'login' ? 'Sign In' : 'Create Account'}</h3>
          <p className="auth-subtitle">
            {mode === 'login'
              ? 'Sign in to save your favorite jobs and track ATS scores.'
              : 'Create your account to unlock full career features.'}
          </p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form" autoComplete="off">
          {mode === 'register' && (
            <>
              <div className="form-group">
                <label className="cute-label">Choose Your Cute Mascot Avatar</label>
                <div className="avatar-picker-grid">
                  {AVATARS.map((item) => (
                    <button
                      key={item.emoji}
                      type="button"
                      className={`avatar-choice-btn ${avatar === item.emoji ? 'selected' : ''}`}
                      onClick={() => setAvatar(item.emoji)}
                      title={item.label}
                    >
                      <span className="avatar-choice-emoji">{item.emoji}</span>
                      <span className="avatar-choice-name">{item.label.split(' ')[0]}</span>
                    </button>
                  ))}
                </div>
              </div>

              <div className="form-group">
                <label className="cute-label" htmlFor="registerName">
                  Full Name
                </label>
                <input
                  id="registerName"
                  type="text"
                  className="cute-input"
                  placeholder="Enter full name"
                  autoComplete="off"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>
            </>
          )}

          <div className="form-group">
            <label className="cute-label" htmlFor="authEmail">
              Email Address
            </label>
            <input
              id="authEmail"
              type="email"
              className="cute-input"
              placeholder="Enter email"
              autoComplete="off"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="cute-label" htmlFor="authPassword">
              Password
            </label>
            <div className="password-input-wrap">
              <input
                id="authPassword"
                type={showPassword ? 'text' : 'password'}
                className="cute-input"
                placeholder="Enter password"
                autoComplete="new-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                minLength={4}
              />
              <button
                type="button"
                className="password-toggle-btn"
                onClick={() => setShowPassword((prev) => !prev)}
                title={showPassword ? 'Hide password' : 'Show password'}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? (
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24" />
                    <line x1="1" y1="1" x2="23" y2="23" />
                  </svg>
                ) : (
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
                    <circle cx="12" cy="12" r="3" />
                  </svg>
                )}
              </button>
            </div>
          </div>

          {mode === 'register' && (
            <div className="form-group">
              <label className="cute-label" htmlFor="registerBio">
                Cute Career Bio
              </label>
              <input
                id="registerBio"
                type="text"
                className="cute-input"
                placeholder="e.g. React & Python developer"
                value={bio}
                onChange={(e) => setBio(e.target.value)}
              />
            </div>
          )}

          {error && <div className="auth-alert error">{error}</div>}
          {successMsg && <div className="auth-alert success">{successMsg}</div>}

          <button className="cute-submit-btn" type="submit" disabled={loading}>
            {loading ? (
              <span className="btn-loading">
                <span className="cute-spinner" /> Signing in...
              </span>
            ) : mode === 'login' ? (
              'Sign In'
            ) : (
              'Create My Account'
            )}
          </button>
        </form>

        <div className="auth-footer-help">
          {mode === 'login' ? (
            <p>
              Don't have an account?{' '}
              <button
                type="button"
                className="auth-link-btn"
                onClick={() => setMode('register')}
              >
                Create Account
              </button>
            </p>
          ) : (
            <p>
              Already have an account?{' '}
              <button
                type="button"
                className="auth-link-btn"
                onClick={() => setMode('login')}
              >
                Sign In
              </button>
            </p>
          )}
        </div>
      </div>
    </div>
  )
}
