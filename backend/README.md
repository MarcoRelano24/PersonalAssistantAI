# AI Chatbot Backend

This is the FastAPI backend for the AI Chatbot application.

## Features

- Multiple LLM provider support (OpenAI, Anthropic)
- Document processing and vector search
- Conversation memory management
- File upload support (PDF, DOCX, Excel, TXT)
- ChromaDB for vector storage
- Sentence transformers for embeddings

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create data directories:
```bash
mkdir -p data/chroma data/conversations data/uploads
```

3. Run the server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

## API Endpoints

- `POST /api/chat` - Send chat messages
- `POST /api/upload` - Upload documents
- `GET /api/conversations` - Get conversation list
- `GET /api/conversations/{id}` - Get conversation history
- `DELETE /api/conversations/{id}` - Delete conversation
- `GET /api/documents` - Get document list
- `DELETE /api/documents/{id}` - Delete document
- `GET /api/providers` - Get available LLM providers

## Environment Variables

You can optionally set default API keys:
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`