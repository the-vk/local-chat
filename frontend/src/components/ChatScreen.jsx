import React, { useState, useEffect, useRef } from 'react'
import api from '../api'
import './ChatScreen.css'

function ChatScreen({ onLogout }) {
  const [messages, setMessages] = useState([])
  const [inputMessage, setInputMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [isSending, setIsSending] = useState(false)
  const messagesEndRef = useRef(null)

  useEffect(() => {
    loadConversation()
  }, [])

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const loadConversation = async () => {
    setIsLoading(true)
    try {
      const response = await api.get('/api/conversation')
      if (response.data.success) {
        setMessages(response.data.conversation)
      }
    } catch (error) {
      console.error('Failed to load conversation:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!inputMessage.trim() || isSending) {
      return
    }

    const userMessage = inputMessage.trim()
    setInputMessage('')
    setIsSending(true)

    // Add user message to UI immediately
    const tempUserMsg = {
      role: 'user',
      content: userMessage,
      timestamp: new Date().toISOString()
    }
    setMessages(prev => [...prev, tempUserMsg])

    try {
      const response = await api.post('/api/chat', { message: userMessage })
      
      if (response.data.success) {
        // Add assistant response
        const assistantMsg = {
          role: 'assistant',
          content: response.data.response,
          timestamp: response.data.timestamp
        }
        setMessages(prev => [...prev, assistantMsg])
      } else {
        // Show error message
        const errorMsg = {
          role: 'assistant',
          content: `Error: ${response.data.error}`,
          timestamp: new Date().toISOString()
        }
        setMessages(prev => [...prev, errorMsg])
      }
    } catch (error) {
      console.error('Failed to send message:', error)
      const errorMsg = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString()
      }
      setMessages(prev => [...prev, errorMsg])
    } finally {
      setIsSending(false)
    }
  }

  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp)
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  }

  return (
    <div className="chat-screen">
      <div className="chat-container">
        {/* Header */}
        <div className="chat-header">
          <div className="header-content">
            <h1>💬 Local Chat</h1>
            <div className="header-actions">
              <button onClick={onLogout} className="logout-button">
                🔓 Lock
              </button>
            </div>
          </div>
        </div>

        {/* Messages */}
        <div className="messages-container">
          {isLoading ? (
            <div className="loading-messages">Loading conversation...</div>
          ) : messages.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">👋</div>
              <h2>Welcome to Local Chat!</h2>
              <p>Start a conversation with your AI assistant.</p>
              <p className="info-text">Your conversations are encrypted and stored locally.</p>
            </div>
          ) : (
            messages.map((msg, index) => (
              <div key={index} className={`message ${msg.role}`}>
                <div className="message-content">
                  <div className="message-text">{msg.content}</div>
                  <div className="message-timestamp">
                    {formatTimestamp(msg.timestamp)}
                  </div>
                </div>
              </div>
            ))
          )}
          {isSending && (
            <div className="message assistant">
              <div className="message-content">
                <div className="message-text typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="input-container">
          <form onSubmit={handleSubmit} className="input-form">
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Type your message..."
              className="message-input"
              disabled={isSending}
              autoFocus
            />
            <button 
              type="submit" 
              className="send-button"
              disabled={!inputMessage.trim() || isSending}
            >
              {isSending ? '⏳' : '📤'}
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}

export default ChatScreen
