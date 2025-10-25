"""
Encrypted Storage Manager
Handles encrypted data files in user's home directory
"""
import os
import json
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
from datetime import datetime
import base64


class EncryptedStorage:
    def __init__(self):
        self.data_dir = self._get_data_directory()
        self.conversation_file = self.data_dir / 'conversation.enc'
        self.memories_file = self.data_dir / 'memories.enc'
        self.key = None
        self._unlocked = False
    
    def _get_data_directory(self) -> Path:
        """Get platform-specific data directory"""
        if os.name == 'nt':  # Windows
            base_dir = Path(os.environ.get('USERPROFILE', ''))
            data_dir = base_dir / 'AppData' / 'Local' / 'local-chat'
        else:  # Unix-based (Linux, macOS)
            base_dir = Path.home()
            data_dir = base_dir / '.local-chat'
        
        # Create directory if it doesn't exist
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir
    
    def _derive_key(self, password: str) -> bytes:
        """Derive AES-256 key from password using SHA-256"""
        return hashlib.sha256(password.encode('utf-8')).digest()
    
    def _encrypt_data(self, data: str, key: bytes) -> bytes:
        """Encrypt data using AES-256-CBC"""
        # Generate random IV
        iv = os.urandom(16)
        
        # Pad data to multiple of 16 bytes
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(data.encode('utf-8')) + padder.finalize()
        
        # Encrypt
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        encrypted = encryptor.update(padded_data) + encryptor.finalize()
        
        # Prepend IV to encrypted data
        return iv + encrypted
    
    def _decrypt_data(self, encrypted_data: bytes, key: bytes) -> Optional[str]:
        """Decrypt data using AES-256-CBC"""
        try:
            # Extract IV (first 16 bytes)
            iv = encrypted_data[:16]
            encrypted = encrypted_data[16:]
            
            # Decrypt
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
            decryptor = cipher.decryptor()
            padded_data = decryptor.update(encrypted) + decryptor.finalize()
            
            # Unpad
            unpadder = padding.PKCS7(128).unpadder()
            data = unpadder.update(padded_data) + unpadder.finalize()
            
            return data.decode('utf-8')
        except Exception as e:
            print(f"Decryption error: {e}")
            return None
    
    def data_exists(self) -> bool:
        """Check if encrypted data files exist"""
        return self.conversation_file.exists() or self.memories_file.exists()
    
    def initialize(self, password: str):
        """Initialize new encrypted storage with empty data"""
        self.key = self._derive_key(password)
        self._unlocked = True
        
        # Create empty conversation and memories
        empty_conversation = json.dumps([])
        empty_memories = json.dumps([])
        
        # Encrypt and save
        encrypted_conversation = self._encrypt_data(empty_conversation, self.key)
        encrypted_memories = self._encrypt_data(empty_memories, self.key)
        
        self.conversation_file.write_bytes(encrypted_conversation)
        self.memories_file.write_bytes(encrypted_memories)
    
    def unlock(self, password: str) -> bool:
        """Unlock storage with password. Returns True if successful."""
        key = self._derive_key(password)
        
        # Try to decrypt conversation file as a test
        if self.conversation_file.exists():
            encrypted_data = self.conversation_file.read_bytes()
            decrypted = self._decrypt_data(encrypted_data, key)
            
            if decrypted is None:
                return False
            
            try:
                json.loads(decrypted)  # Verify it's valid JSON
            except json.JSONDecodeError:
                return False
        
        self.key = key
        self._unlocked = True
        return True
    
    def lock(self):
        """Lock storage (clear key from memory)"""
        self.key = None
        self._unlocked = False
    
    def is_unlocked(self) -> bool:
        """Check if storage is unlocked"""
        return self._unlocked and self.key is not None
    
    def get_conversation(self) -> List[Dict[str, Any]]:
        """Get decrypted conversation history"""
        if not self.is_unlocked():
            raise ValueError('Storage is locked')
        
        if not self.conversation_file.exists():
            return []
        
        encrypted_data = self.conversation_file.read_bytes()
        decrypted = self._decrypt_data(encrypted_data, self.key)
        
        if decrypted is None:
            raise ValueError('Failed to decrypt conversation')
        
        return json.loads(decrypted)
    
    def save_conversation(self, conversation: List[Dict[str, Any]]):
        """Save encrypted conversation history"""
        if not self.is_unlocked():
            raise ValueError('Storage is locked')
        
        data = json.dumps(conversation, indent=2)
        encrypted = self._encrypt_data(data, self.key)
        self.conversation_file.write_bytes(encrypted)
    
    def get_memories(self) -> List[Dict[str, Any]]:
        """Get decrypted memories"""
        if not self.is_unlocked():
            raise ValueError('Storage is locked')
        
        if not self.memories_file.exists():
            return []
        
        encrypted_data = self.memories_file.read_bytes()
        decrypted = self._decrypt_data(encrypted_data, self.key)
        
        if decrypted is None:
            raise ValueError('Failed to decrypt memories')
        
        return json.loads(decrypted)
    
    def add_memories(self, new_memories: List[Dict[str, Any]]):
        """Add new memories with timestamps"""
        if not self.is_unlocked():
            raise ValueError('Storage is locked')
        
        memories = self.get_memories()
        
        # Add timestamp to each new memory
        for memory in new_memories:
            if 'timestamp' not in memory:
                memory['timestamp'] = datetime.now().isoformat()
            memories.append(memory)
        
        # Save updated memories
        data = json.dumps(memories, indent=2)
        encrypted = self._encrypt_data(data, self.key)
        self.memories_file.write_bytes(encrypted)
