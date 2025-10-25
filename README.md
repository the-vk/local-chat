# Local Chat Application

A secure, single-user chat application with encrypted local storage and AI assistant capabilities powered by a local LLM.

## Features

- 🔐 **Password-Protected**: Single-user application with password authentication
- 🔒 **AES-256 Encryption**: All data encrypted with key derived from your password
- 💾 **Local Storage**: Data stored in your user directory
  - Windows: `%USERPROFILE%\AppData\Local\local-chat`
  - Unix/Linux/macOS: `~/.local-chat`
- 🤖 **Local AI**: Uses local LLM (gpt5-mini or compatible models via Ollama)
- 🧠 **Memory System**: Automatically extracts and stores memories from conversations
- 🎨 **Modern UI**: Clean React-based interface with real-time chat

## Prerequisites

1. **Python 3.8+**
2. **Node.js 16+**
3. **Local LLM Server** (Ollama recommended)

### Setting up Ollama

1. Install Ollama from [ollama.ai](https://ollama.ai)
2. Pull a model (you can use any model, just update the model name in the backend):
   ```bash
   ollama pull mistral
   # or
   ollama pull llama2
   # or any other model you prefer
   ```
3. The server runs automatically on `http://localhost:11434`

**Note**: The application is configured to use `gpt5-mini` model. To use a different model:
- Edit `backend/chat.py` and change the `model_name` parameter in the `ChatBot` class initialization

## Installation

### Backend Setup

1. Navigate to the backend directory:
   ```powershell
   cd backend
   ```

2. Create a virtual environment (recommended):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```powershell
   cd ..\frontend
   ```

2. Install dependencies:
   ```powershell
   npm install
   ```

## Running the Application

You need to run both backend and frontend servers:

### Terminal 1 - Backend

```powershell
cd backend
.\venv\Scripts\Activate.ps1  # If using virtual environment
python app.py
```

The backend will start on `http://localhost:5000`

### Terminal 2 - Frontend

```powershell
cd frontend
npm run dev
```

The frontend will start on `http://localhost:3000`

### Terminal 3 - Ollama (if not running as service)

```powershell
ollama serve
```

## Usage

1. Open your browser to `http://localhost:3000`
2. Enter a password on the authentication screen
   - If this is your first time, a new encrypted storage will be created
   - If data exists, your password will be validated
3. Start chatting with the AI assistant
4. Your conversations are automatically encrypted and saved
5. The AI builds memories from your conversations for personalized responses

## Project Structure

```
local-chat/
├── backend/
│   ├── app.py              # Flask application entry point
│   ├── auth.py             # Session management
│   ├── storage.py          # Encrypted storage handler
│   ├── chat.py             # AI chatbot integration
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AuthScreen.jsx    # Password authentication UI
│   │   │   ├── AuthScreen.css
│   │   │   ├── ChatScreen.jsx    # Chat interface
│   │   │   └── ChatScreen.css
│   │   ├── App.jsx         # Main app component
│   │   ├── api.js          # API client
│   │   └── main.jsx        # React entry point
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## API Endpoints

- `POST /api/auth` - Authenticate with password
- `POST /api/logout` - End session and lock storage
- `POST /api/chat` - Send message and get response
- `GET /api/conversation` - Get full conversation history
- `GET /api/memories` - Get stored memories
- `GET /api/health` - Health check

## Security Features

- **AES-256 encryption** for all stored data
- **Key derivation** from password using SHA-256
- **HTTP-only session cookies** (cleared when browser closes)
- **No data leaves your computer** - everything is local
- **Password never stored** - only used for key derivation

## Customization

### Change LLM Model

Edit `backend/chat.py`:
```python
class ChatBot:
    def __init__(self, model_name: str = "your-model-name", ...):
```

### Change LLM Server URL

Edit `backend/chat.py`:
```python
class ChatBot:
    def __init__(self, ..., base_url: str = "http://your-server:port"):
```

### Adjust Memory Extraction Frequency

Edit `backend/app.py` in the `/api/chat` endpoint:
```python
# Currently extracts memories every 10 messages
if len(conversation) % 10 == 0:
```

## Troubleshooting

### "Cannot connect to the local LLM server"

- Ensure Ollama is running: `ollama serve`
- Check if the model is available: `ollama list`
- Verify the model name in `backend/chat.py` matches an available model

### "Invalid password"

- The password is used to decrypt your data
- If you forgot your password, you'll need to delete the data directory (this will lose all data)

### Backend connection errors

- Verify backend is running on port 5000
- Check firewall settings
- Ensure no other application is using port 5000

### Frontend can't reach backend

- Check that CORS is properly configured
- Verify both servers are running
- Check browser console for detailed errors

## Development

- Backend uses Flask with hot reload enabled in debug mode
- Frontend uses Vite with hot module replacement
- Edit files and changes will be reflected automatically

## Production Deployment

For production use:

1. Set `secure=True` for cookies in `backend/app.py`
2. Use HTTPS
3. Set `debug=False` in Flask
4. Build frontend: `npm run build`
5. Serve frontend build with a proper web server
6. Consider using a production WSGI server like gunicorn for Flask

## License

This project is provided as-is for personal use.
