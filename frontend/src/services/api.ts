import { ChatRequest, ChatResponse, Conversation, Document, Providers } from '../types';

const API_BASE_URL = 'http://localhost:8000';

const handleResponse = async (response: Response) => {
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Network error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }
  return response.json();
};

export const chatAPI = {
  sendMessage: async (request: ChatRequest): Promise<ChatResponse> => {
    const response = await fetch(`${API_BASE_URL}/api/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });
    return handleResponse(response);
  },

  uploadFile: async (file: File): Promise<{ message: string }> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(`${API_BASE_URL}/api/upload`, {
      method: 'POST',
      body: formData,
    });
    return handleResponse(response);
  },

  getConversations: async (): Promise<{ conversations: Conversation[] }> => {
    const response = await fetch(`${API_BASE_URL}/api/conversations`);
    return handleResponse(response);
  },

  getConversation: async (id: string): Promise<{ messages: any[] }> => {
    const response = await fetch(`${API_BASE_URL}/api/conversations/${id}`);
    return handleResponse(response);
  },

  deleteConversation: async (id: string): Promise<{ message: string }> => {
    const response = await fetch(`${API_BASE_URL}/api/conversations/${id}`, {
      method: 'DELETE',
    });
    return handleResponse(response);
  },

  getDocuments: async (): Promise<{ documents: Document[] }> => {
    const response = await fetch(`${API_BASE_URL}/api/documents`);
    return handleResponse(response);
  },

  deleteDocument: async (id: string): Promise<{ message: string }> => {
    const response = await fetch(`${API_BASE_URL}/api/documents/${id}`, {
      method: 'DELETE',
    });
    return handleResponse(response);
  },

  getProviders: async (): Promise<{ providers: Providers }> => {
    const response = await fetch(`${API_BASE_URL}/api/providers`);
    return handleResponse(response);
  },
};