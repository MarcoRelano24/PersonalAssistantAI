import os
# Suppress ChromaDB telemetry warnings
os.environ["ANONYMIZED_TELEMETRY"] = "False"
from typing import List, Optional, Dict, Any
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import chromadb
from sentence_transformers import SentenceTransformer
import json
import uuid
import asyncio
from datetime import datetime

from services.llm_service import LLMService
from services.document_service import DocumentService
from services.memory_service import MemoryService
from models.chat_models import ChatRequest, ChatResponse, Message, ConversationHistory

# Initialize services
document_service = DocumentService()
memory_service = MemoryService()
llm_service = LLMService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await memory_service.initialize()
    yield
    # Shutdown (if needed)

app = FastAPI(title="AI Chatbot API", version="1.0.0", lifespan=lifespan)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "AI Chatbot API is running"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Handle chat requests with context from documents and memory"""
    try:
        # Get conversation history
        conversation_id = request.conversation_id or str(uuid.uuid4())
        history = await memory_service.get_conversation_history(conversation_id)
        
        # Search relevant documents if available
        relevant_docs = []
        if request.message:
            all_docs = await document_service.search_documents(
                request.message, 
                limit=15  # Increased significantly for more comprehensive results
            )
            # Filter for high relevance only (minimum threshold for fact-based responses)
            relevant_docs = [doc for doc in all_docs if doc.get('score', 0) > 0.3]
            
            # Log document retrieval for fact-based responses
            print(f"Query: {request.message}")
            print(f"Found {len(all_docs)} total documents, {len(relevant_docs)} above relevance threshold (0.3)")
            if relevant_docs:
                print("Relevant documents:")
                for doc in relevant_docs[:3]:  # Show top 3
                    print(f"  - {doc.get('metadata', {}).get('filename', 'Unknown')} (score: {doc.get('score', 0):.3f})")
            else:
                print("No relevant documents found - will respond with knowledge base limitation message")
        
        # Generate response
        response = await llm_service.generate_response(
            message=request.message,
            conversation_history=history.messages if history else [],
            relevant_documents=relevant_docs,
            provider=request.provider,
            model=request.model,
            api_key=request.api_key
        )
        
        # Save to memory
        await memory_service.add_message(
            conversation_id, 
            Message(role="user", content=request.message, timestamp=datetime.now())
        )
        await memory_service.add_message(
            conversation_id,
            Message(role="assistant", content=response.content, timestamp=datetime.now())
        )
        
        return ChatResponse(
            message=response.content,
            conversation_id=conversation_id,
            token_usage=response.token_usage,
            relevant_documents=len(relevant_docs)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload and process documents for the knowledge base"""
    try:
        # Check file size (limit to 50MB)
        content = await file.read()
        if len(content) > 50 * 1024 * 1024:  # 50MB limit
            raise HTTPException(status_code=413, detail="File too large. Maximum size is 50MB.")
        
        # Save uploaded file
        file_path = f"./data/uploads/{file.filename}"
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, "wb") as buffer:
            buffer.write(content)
        
        # Process document
        success = await document_service.process_document(file_path, file.filename)
        
        if success:
            return {"message": f"File {file.filename} processed successfully"}
        else:
            # Clean up the uploaded file if processing failed
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(status_code=500, detail="Failed to process file - file may be too large or corrupted")
            
    except HTTPException:
        raise
    except MemoryError:
        # Clean up the uploaded file if memory error occurred
        file_path = f"./data/uploads/{file.filename}"
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=507, detail="File too large to process - insufficient memory")
    except Exception as e:
        # Clean up the uploaded file if any other error occurred
        file_path = f"./data/uploads/{file.filename}"
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.get("/api/conversations")
async def get_conversations():
    """Get list of all conversations"""
    try:
        conversations = await memory_service.get_all_conversations()
        return {"conversations": conversations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Get specific conversation history"""
    try:
        history = await memory_service.get_conversation_history(conversation_id)
        if not history:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation"""
    try:
        await memory_service.delete_conversation(conversation_id)
        return {"message": "Conversation deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents")
async def get_documents():
    """Get list of uploaded documents"""
    try:
        documents = await document_service.get_all_documents()
        return {"documents": documents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/documents/{filename}")
async def delete_document(filename: str):
    """Delete a document from knowledge base"""
    try:
        success = await document_service.delete_document(filename)
        if success:
            return {"message": f"Document {filename} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Document not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/providers")
async def get_providers():
    """Get available LLM providers and models"""
    return {
        "providers": {
            "openai": {
                "name": "OpenAI",
                "models": [
                    "gpt-4o-mini",
                    "gpt-4o", 
                    "gpt-4-turbo",
                    "gpt-4",
                    "gpt-3.5-turbo"
                ]
            },
            "anthropic": {
                "name": "Anthropic", 
                "models": [
                    "claude-3-5-sonnet-20241022",
                    "claude-3-5-haiku-20241022",
                    "claude-3-opus-20240229", 
                    "claude-3-sonnet-20240229", 
                    "claude-3-haiku-20240307"
                ]
            }
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)