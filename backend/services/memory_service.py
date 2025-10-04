import json
import os
import uuid
from typing import List, Optional, Dict, Any
from datetime import datetime
from models.chat_models import Message, ConversationHistory

class MemoryService:
    def __init__(self, data_dir: str = "./data/conversations"):
        self.data_dir = data_dir
        
    async def initialize(self):
        """Initialize memory storage"""
        os.makedirs(self.data_dir, exist_ok=True)
    
    async def add_message(self, conversation_id: str, message: Message):
        """Add a message to conversation history"""
        try:
            history = await self.get_conversation_history(conversation_id)
            
            if not history:
                history = ConversationHistory(
                    conversation_id=conversation_id,
                    messages=[],
                    created_at=datetime.now(),
                    updated_at=datetime.now()
                )
            
            history.messages.append(message)
            history.updated_at = datetime.now()
            
            # Save to file
            await self._save_conversation(history)
            
        except Exception as e:
            print(f"Error adding message to conversation {conversation_id}: {e}")
    
    async def get_conversation_history(self, conversation_id: str) -> Optional[ConversationHistory]:
        """Get conversation history by ID"""
        try:
            file_path = os.path.join(self.data_dir, f"{conversation_id}.json")
            
            if not os.path.exists(file_path):
                return None
            
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
            # Convert dict to ConversationHistory object
            messages = []
            for msg_data in data.get('messages', []):
                messages.append(Message(
                    role=msg_data['role'],
                    content=msg_data['content'],
                    timestamp=datetime.fromisoformat(msg_data['timestamp'])
                ))
            
            return ConversationHistory(
                conversation_id=data['conversation_id'],
                messages=messages,
                created_at=datetime.fromisoformat(data['created_at']),
                updated_at=datetime.fromisoformat(data['updated_at'])
            )
            
        except Exception as e:
            print(f"Error getting conversation history {conversation_id}: {e}")
            return None
    
    async def get_all_conversations(self) -> List[Dict[str, Any]]:
        """Get list of all conversations"""
        try:
            conversations = []
            
            if not os.path.exists(self.data_dir):
                return conversations
            
            for filename in os.listdir(self.data_dir):
                if filename.endswith('.json'):
                    conversation_id = filename[:-5]  # Remove .json extension
                    history = await self.get_conversation_history(conversation_id)
                    
                    if history and history.messages:
                        # Get first user message as preview
                        preview = "New conversation"
                        for msg in history.messages:
                            if msg.role == "user":
                                preview = msg.content[:100] + "..." if len(msg.content) > 100 else msg.content
                                break
                        
                        conversations.append({
                            "id": conversation_id,
                            "preview": preview,
                            "created_at": history.created_at.isoformat(),
                            "updated_at": history.updated_at.isoformat(),
                            "message_count": len(history.messages)
                        })
            
            # Sort by updated_at (most recent first)
            conversations.sort(key=lambda x: x['updated_at'], reverse=True)
            return conversations
            
        except Exception as e:
            print(f"Error getting all conversations: {e}")
            return []
    
    async def delete_conversation(self, conversation_id: str):
        """Delete a conversation"""
        try:
            file_path = os.path.join(self.data_dir, f"{conversation_id}.json")
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Error deleting conversation {conversation_id}: {e}")
    
    async def _save_conversation(self, history: ConversationHistory):
        """Save conversation to file"""
        try:
            file_path = os.path.join(self.data_dir, f"{history.conversation_id}.json")
            
            # Convert to dict for JSON serialization
            data = {
                "conversation_id": history.conversation_id,
                "messages": [
                    {
                        "role": msg.role,
                        "content": msg.content,
                        "timestamp": msg.timestamp.isoformat()
                    }
                    for msg in history.messages
                ],
                "created_at": history.created_at.isoformat(),
                "updated_at": history.updated_at.isoformat()
            }
            
            with open(file_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=2, ensure_ascii=False)
                
        except Exception as e:
            print(f"Error saving conversation {history.conversation_id}: {e}")
    
    def get_conversation_summary(self, messages: List[Message], max_tokens: int = 500) -> str:
        """Create a summary of conversation for token optimization"""
        if not messages:
            return ""
        
        # Simple summarization - take recent messages
        recent_messages = messages[-10:]  # Last 10 messages
        
        summary = []
        for msg in recent_messages:
            # Truncate long messages
            content = msg.content[:200] + "..." if len(msg.content) > 200 else msg.content
            summary.append(f"{msg.role}: {content}")
        
        return "\n".join(summary)