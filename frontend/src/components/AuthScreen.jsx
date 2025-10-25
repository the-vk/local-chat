import React, { useState } from 'react'
import api from '../api'
import './AuthScreen.css'

function AuthScreen({ onAuthSuccess }) {
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!password) {
      setError('Password is required')
      return
    }

    setIsLoading(true)
    setError('')

    try {
      const response = await api.post('/api/auth', { password })
      
      if (response.data.success) {
        if (response.data.isNew) {
          setError('') // Clear error, show success message
          setTimeout(() => {
            onAuthSuccess()
          }, 500)
        } else {
          onAuthSuccess()
        }
      } else {
        setError(response.data.error || 'Authentication failed')
      }
    } catch (err) {
      if (err.response?.status === 401) {
        setError('Invalid password')
      } else {
        setError(err.response?.data?.error || 'Connection error. Please ensure the backend is running.')
      }
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="auth-screen">
      <div className="auth-container">
        <div className="auth-header">
          <h1>🔒 Local Chat</h1>
          <p>Enter your password to unlock</p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter password"
              className="password-input"
              disabled={isLoading}
              autoFocus
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          <button 
            type="submit" 
            className="submit-button"
            disabled={isLoading}
          >
            {isLoading ? 'Authenticating...' : 'Unlock'}
          </button>
        </form>

        <div className="auth-info">
          <p>🔐 Your data is encrypted with AES-256</p>
          <p>💾 Stored locally on your computer</p>
        </div>
      </div>
    </div>
  )
}

export default AuthScreen
