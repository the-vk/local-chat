"""
Local Chat Application - Flask Backend
Secure single-user chat application with encrypted storage
"""
from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
from datetime import datetime
import os
from pathlib import Path

from auth import AuthManager
from storage import EncryptedStorage
from chat import ChatBot

app = Flask(__name__)
CORS(app, supports_credentials=True)

# Initialize components
auth_manager = AuthManager()
storage = EncryptedStorage()
chatbot = ChatBot()


@app.route('/api/auth', methods=['POST'])
def authenticate():
    """
    Authenticate user with password.
    Creates initial data files if they don't exist.
    Returns success/failure and sets session cookie on success.
    """
    try:
        data = request.get_json()
        password = data.get('password')
        
        if not password:
            return jsonify({'success': False, 'error': 'Password is required'}), 400
        
        # Check if data files exist
        data_exists = storage.data_exists()
        
        if data_exists:
            # Try to decrypt existing data
            success = storage.unlock(password)
            if not success:
                return jsonify({'success': False, 'error': 'Invalid password'}), 401
        else:
            # Initialize new encrypted storage with this password
            storage.initialize(password)
        
        # Create session token
        token = auth_manager.create_session(password)
        
        # Set httponly session cookie
        response = make_response(jsonify({
            'success': True,
            'isNew': not data_exists
        }))
        
        # Session cookie (deleted when browser closes)
        response.set_cookie(
            'session_token',
            token,
            httponly=True,
            secure=False,  # Set to True in production with HTTPS
            samesite='Lax',
            max_age=None  # Session cookie
        )
        
        return response
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/logout', methods=['POST'])
def logout():
    """Clear session and lock storage"""
    try:
        token = request.cookies.get('session_token')
        if token:
            auth_manager.destroy_session(token)
        
        storage.lock()
        
        response = make_response(jsonify({'success': True}))
        response.set_cookie('session_token', '', expires=0)
        return response
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Process chat message and return response.
    Requires valid session cookie.
    """
    try:
        # Verify session
        token = request.cookies.get('session_token')
        if not token or not auth_manager.verify_session(token):
            return jsonify({'success': False, 'error': 'Unauthorized'}), 401
        
        # Get password from session
        password = auth_manager.get_password(token)
        if not storage.is_unlocked():
            storage.unlock(password)
        
        data = request.get_json()
        message = data.get('message')
        
        if not message:
            return jsonify({'success': False, 'error': 'Message is required'}), 400
        
        # Get conversation history and memories
        conversation = storage.get_conversation()
        memories = storage.get_memories()
        
        # Add user message to conversation
        user_msg = {
            'role': 'user',
            'content': message,
            'timestamp': datetime.now().isoformat()
        }
        conversation.append(user_msg)
        
        # Generate response using chatbot
        response_text = chatbot.generate_response(message, conversation, memories)
        
        # Add assistant response to conversation
        assistant_msg = {
            'role': 'assistant',
            'content': response_text,
            'timestamp': datetime.now().isoformat()
        }
        conversation.append(assistant_msg)
        
        # Save updated conversation
        storage.save_conversation(conversation)
        
        # Periodically update memories (every 5 messages)
        if len(conversation) % 10 == 0:
            new_memories = chatbot.extract_memories(conversation[-10:])
            if new_memories:
                storage.add_memories(new_memories)
        
        return jsonify({
            'success': True,
            'response': response_text,
            'timestamp': assistant_msg['timestamp']
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/conversation', methods=['GET'])
def get_conversation():
    """Get full conversation history"""
    try:
        token = request.cookies.get('session_token')
        if not token or not auth_manager.verify_session(token):
            return jsonify({'success': False, 'error': 'Unauthorized'}), 401
        
        password = auth_manager.get_password(token)
        if not storage.is_unlocked():
            storage.unlock(password)
        
        conversation = storage.get_conversation()
        return jsonify({
            'success': True,
            'conversation': conversation
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/memories', methods=['GET'])
def get_memories():
    """Get stored memories"""
    try:
        token = request.cookies.get('session_token')
        if not token or not auth_manager.verify_session(token):
            return jsonify({'success': False, 'error': 'Unauthorized'}), 401
        
        password = auth_manager.get_password(token)
        if not storage.is_unlocked():
            storage.unlock(password)
        
        memories = storage.get_memories()
        return jsonify({
            'success': True,
            'memories': memories
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()})


if __name__ == '__main__':
    app.run(debug=True, port=5000)
