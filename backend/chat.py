"""
ChatBot Implementation
Integrates with local LLM (Ollama/llama.cpp) for chat functionality
"""
import json
from typing import List, Dict, Any
import requests
from datetime import datetime


class ChatBot:
    def __init__(self, model_name: str = "openchat", base_url: str = "http://localhost:11434"):
        """
        Initialize chatbot with local LLM
        
        Args:
            model_name: Name of the model to use (e.g., 'gpt5-mini', 'llama2', 'mistral')
            base_url: Base URL for the local LLM server (Ollama default: http://localhost:11434)
        """
        self.model_name = model_name
        self.base_url = base_url
        self.api_endpoint = f"{base_url}/api/generate"
        self.chat_endpoint = f"{base_url}/api/chat"
    
    def _format_context(self, memories: List[Dict[str, Any]]) -> str:
        """Format memories into context string"""
        if not memories:
            return ""
        
        context_parts = ["# Context from previous conversations:"]
        for memory in memories[-20:]:  # Use last 20 memories
            timestamp = memory.get('timestamp', 'Unknown time')
            content = memory.get('content', '')
            context_parts.append(f"- [{timestamp}] {content}")
        
        return "\n".join(context_parts)
    
    def _build_system_prompt(self, memories: List[Dict[str, Any]]) -> str:
        """Build system prompt with context"""
        base_prompt = """You are a helpful, friendly AI assistant. You maintain context across conversations using your memory system.

When responding:
- Be conversational and natural
- Use memories from previous conversations to provide personalized responses
- Be concise but informative
- If you remember something about the user, reference it naturally
"""
        
        context = self._format_context(memories)
        if context:
            return f"{base_prompt}\n\n{context}"
        
        return base_prompt
    
    def generate_response(
        self, 
        message: str, 
        conversation: List[Dict[str, Any]], 
        memories: List[Dict[str, Any]]
    ) -> str:
        """
        Generate response using local LLM
        
        Args:
            message: Current user message
            conversation: Full conversation history
            memories: Stored memories from previous conversations
        
        Returns:
            Generated response text
        """
        try:
            # Build messages for chat API
            messages = []
            
            # Add system prompt with memories
            system_prompt = self._build_system_prompt(memories)
            messages.append({
                "role": "system",
                "content": system_prompt
            })
            
            # Add recent conversation history (last 10 messages)
            recent_conversation = conversation[-10:] if len(conversation) > 10 else conversation
            for msg in recent_conversation:
                if msg['role'] in ['user', 'assistant']:
                    messages.append({
                        "role": msg['role'],
                        "content": msg['content']
                    })
            
            # Call local LLM API (Ollama chat endpoint)
            response = requests.post(
                self.chat_endpoint,
                json={
                    "model": self.model_name,
                    "messages": messages,
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['message']['content']
            else:
                # Fallback response
                return f"I apologize, but I'm having trouble connecting to my language model (Status: {response.status_code}). Please make sure the local LLM server is running."
        
        except requests.exceptions.ConnectionError:
            return "I apologize, but I cannot connect to the local LLM server. Please ensure Ollama (or your LLM server) is running and accessible at " + self.base_url
        
        except Exception as e:
            return f"I encountered an error while processing your message: {str(e)}"
    
    def extract_memories(self, recent_messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract important information from recent conversation to store as memories
        
        Args:
            recent_messages: Recent conversation messages
        
        Returns:
            List of memory objects
        """
        try:
            # Build a prompt to extract key information
            conversation_text = "\n".join([
                f"{msg['role']}: {msg['content']}" 
                for msg in recent_messages
            ])
            
            extract_prompt = f"""Analyze this conversation and extract 1-3 key facts or topics that should be remembered for future conversations. 
Focus on:
- User preferences or interests
- Important facts mentioned by the user
- Topics the user is interested in
- User's goals or projects

Conversation:
{conversation_text}

Respond with a JSON array of strings, where each string is a concise memory. Example:
["User is interested in Python programming", "User prefers dark mode interfaces"]

If there's nothing important to remember, respond with an empty array: []
"""
            
            response = requests.post(
                self.api_endpoint,
                json={
                    "model": self.model_name,
                    "prompt": extract_prompt,
                    "stream": False,
                    "format": "json"
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                response_text = result['response'].strip()
                
                # Parse JSON response
                try:
                    memory_strings = json.loads(response_text)
                    if isinstance(memory_strings, list):
                        return [
                            {
                                "content": mem,
                                "timestamp": datetime.now().isoformat()
                            }
                            for mem in memory_strings if mem
                        ]
                except json.JSONDecodeError:
                    pass
            
            return []
        
        except Exception as e:
            print(f"Error extracting memories: {e}")
            return []
