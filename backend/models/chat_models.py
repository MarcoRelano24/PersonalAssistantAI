from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class Message(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    provider: str = "openai"
    model: str = "gpt-3.5-turbo"
    api_key: str

class ChatResponse(BaseModel):
    message: str
    conversation_id: str
    token_usage: Optional[Dict[str, int]] = None
    relevant_documents: int = 0

class ConversationHistory(BaseModel):
    conversation_id: str
    messages: List[Message]
    created_at: datetime
    updated_at: datetime

class Document(BaseModel):
    id: str
    filename: str
    content: str
    metadata: Dict[str, Any]
    created_at: datetime