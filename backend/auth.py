"""
Authentication Manager
Handles session tokens and password management
"""
import secrets
import hashlib
from datetime import datetime, timedelta


class AuthManager:
    def __init__(self):
        self.sessions = {}  # token -> {password, created_at}
    
    def create_session(self, password: str) -> str:
        """Create a new session token for the given password"""
        token = secrets.token_urlsafe(32)
        self.sessions[token] = {
            'password': password,
            'created_at': datetime.now()
        }
        return token
    
    def verify_session(self, token: str) -> bool:
        """Verify if session token is valid"""
        return token in self.sessions
    
    def get_password(self, token: str) -> str:
        """Get password associated with session token"""
        if token not in self.sessions:
            raise ValueError('Invalid session token')
        return self.sessions[token]['password']
    
    def destroy_session(self, token: str):
        """Destroy a session"""
        if token in self.sessions:
            del self.sessions[token]
    
    def cleanup_old_sessions(self, max_age_hours: int = 24):
        """Remove sessions older than max_age_hours"""
        now = datetime.now()
        expired_tokens = []
        
        for token, session_data in self.sessions.items():
            age = now - session_data['created_at']
            if age > timedelta(hours=max_age_hours):
                expired_tokens.append(token)
        
        for token in expired_tokens:
            del self.sessions[token]
