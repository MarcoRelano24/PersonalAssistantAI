export interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

export interface ChatRequest {
  message: string;
  conversation_id?: string;
  provider: string;
  model: string;
  api_key: string;
}

export interface ChatResponse {
  message: string;
  conversation_id: string;
  token_usage?: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
  relevant_documents: number;
}

export interface Conversation {
  id: string;
  preview: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface Document {
  id: string;
  filename: string;
  created_at: string;
}

export interface LLMProvider {
  name: string;
  models: string[];
}

export interface Providers {
  [key: string]: LLMProvider;
}