import React, { useState, useEffect } from 'react'
import AuthScreen from './components/AuthScreen'
import ChatScreen from './components/ChatScreen'
import api from './api'
import './App.css'

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    // Check if already authenticated by trying to fetch conversation
    checkAuth()
  }, [])

  const checkAuth = async () => {
    try {
      const response = await api.get('/api/conversation')
      if (response.data.success) {
        setIsAuthenticated(true)
      }
    } catch (error) {
      // Not authenticated, that's fine
      setIsAuthenticated(false)
    } finally {
      setIsLoading(false)
    }
  }

  const handleAuthSuccess = () => {
    setIsAuthenticated(true)
  }

  const handleLogout = async () => {
    try {
      await api.post('/api/logout')
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      setIsAuthenticated(false)
    }
  }

  if (isLoading) {
    return (
      <div className="app">
        <div className="loading">Loading...</div>
      </div>
    )
  }

  return (
    <div className="app">
      {!isAuthenticated ? (
        <AuthScreen onAuthSuccess={handleAuthSuccess} />
      ) : (
        <ChatScreen onLogout={handleLogout} />
      )}
    </div>
  )
}

export default App
