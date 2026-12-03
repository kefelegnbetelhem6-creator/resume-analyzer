import React, { useState } from 'react'

export default function LoginPage({ onAuthSuccess, theme, toggleTheme }) {
  const [mode, setMode] = useState('login') // 'login' | 'register'
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [name, setName] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [successMsg, setSuccessMsg] = useState('')

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setSuccessMsg('')
    setLoading(true)

    const endpoint = mode === 'login' ? '/api/auth/login' : '/api/auth/register'
    const initials = (name.trim() || 'User').charAt(0).toUpperCase()
    const payload =
      mode === 'login'
        ? { email, password }
        : { name: name.trim() || 'User', email, password, avatar: initials, bio: 'Software Engineer' }

    try {
      const res = await fetch(`http://127.0.0.1:8000${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      const data = await res.json()

      if (!res.ok) {
        throw new Error(data.detail || 'Authentication failed. Please check your credentials.')
      }

      if (mode === 'register') {
        // Do not auto-login to dashboard. Switch to sign in mode.
        setSuccessMsg('Account created successfully! Please sign in with your credentials.')
        setMode('login')
        setPassword('')
        return
      }

      // Login success
      localStorage.setItem('cute_token', data.token)
      localStorage.setItem('cute_user', JSON.stringify(data.user))
      sessionStorage.setItem('mochi_active_session', 'true')
      setSuccessMsg(data.message || 'Authenticated successfully.')

      setTimeout(() => {
        onAuthSuccess(data.user, data.token)
      }, 400)
    } catch (err) {
      setError(err.message || 'Unable to connect to the authentication server.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="login-clean-page">
      {/* Top right theme toggle */}
      <div className="login-clean-topbar">
        <button
          type="button"
          className="theme-toggle-btn"
          onClick={toggleTheme}
          title="Toggle light / dark theme"
        >
          {theme === 'blossom' ? 'Dark Mode' : 'Light Mode'}
        </button>
      </div>

      {/* Centered Login Card */}
      <div className="login-clean-center">
        <div className="login-clean-card animate-scale-in">
          {/* Brand & Title */}
          <div className="login-clean-header">
            <div className="login-clean-logo-badge">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                <polyline points="14 2 14 8 20 8" />
                <line x1="16" y1="13" x2="8" y2="13" />
                <line x1="16" y1="17" x2="8" y2="17" />
                <polyline points="10 9 9 9 8 9" />
              </svg>
            </div>
            <h2>{mode === 'login' ? 'Sign In' : 'Create Account'}</h2>
            <p className="login-clean-sub">
              {mode === 'login'
                ? 'Sign in to access your dashboard'
                : 'Create an account to get started'}
            </p>
          </div>

          <form onSubmit={handleSubmit} className="auth-form" autoComplete="off">
            {mode === 'register' && (
              <div className="form-group">
                <label className="clean-label" htmlFor="registerName">
                  Full Name
                </label>
                <input
                  id="registerName"
                  type="text"
                  className="clean-input"
                  placeholder="Enter full name"
                  autoComplete="off"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>
            )}

            <div className="form-group">
              <label className="clean-label" htmlFor="authEmail">
                Email Address
              </label>
              <input
                id="authEmail"
                type="email"
                className="clean-input"
                placeholder="Enter email"
                autoComplete="off"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label className="clean-label" htmlFor="authPassword">
                Password
              </label>
              <div className="password-input-wrap">
                <input
                  id="authPassword"
                  type={showPassword ? 'text' : 'password'}
                  className="clean-input"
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

            {error && <div className="clean-alert error">{error}</div>}
            {successMsg && <div className="clean-alert success">{successMsg}</div>}

            <button className="clean-submit-btn" type="submit" disabled={loading}>
              {loading ? (
                <span className="btn-loading">
                  <span className="clean-spinner" />
                  {mode === 'login' ? 'Signing in...' : 'Creating account...'}
                </span>
              ) : mode === 'login' ? (
                'Sign In'
              ) : (
                'Create Account'
              )}
            </button>
          </form>

          {/* Create Account placed below Sign In, or Sign In placed below Create Account */}
          <div className="login-clean-switch-container">
            {mode === 'login' ? (
              <p className="login-clean-switch-text">
                Don't have an account?{' '}
                <button
                  type="button"
                  className="login-clean-switch-btn"
                  onClick={() => {
                    setMode('register')
                    setError('')
                    setSuccessMsg('')
                  }}
                >
                  Create Account
                </button>
              </p>
            ) : (
              <p className="login-clean-switch-text">
                Already have an account?{' '}
                <button
                  type="button"
                  className="login-clean-switch-btn"
                  onClick={() => {
                    setMode('login')
                    setError('')
                    setSuccessMsg('')
                  }}
                >
                  Sign In
                </button>
              </p>
            )}
          </div>

          <div className="login-clean-footer">
            <span>Secure Authentication &middot; Private Session</span>
          </div>
        </div>
      </div>
    </div>
  )
}
