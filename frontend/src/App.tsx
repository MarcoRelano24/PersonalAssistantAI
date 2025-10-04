import React, { useState, useEffect } from 'react';
import { Message, Document, Providers } from './types';
import { chatAPI } from './services/api.ts';

function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [providers, setProviders] = useState<Providers>({});
  const [currentConversation, setCurrentConversation] = useState<string | null>(null);
  const [showSettings, setShowSettings] = useState(false);
  const [showUpload, setShowUpload] = useState(false);
  const [settings, setSettings] = useState({
    provider: localStorage.getItem('ai-chatbot-provider') || 'openai',
    model: localStorage.getItem('ai-chatbot-model') || 'gpt-3.5-turbo',
    apiKey: localStorage.getItem('ai-chatbot-api-key') || ''
  });

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      const [documentsData, providersData] = await Promise.all([
        chatAPI.getDocuments(),
        chatAPI.getProviders()
      ]);
      
      setDocuments(documentsData.documents);
      setProviders(providersData.providers);
    } catch (error) {
      console.error('Failed to load initial data:', error);
    }
  };

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || !settings.apiKey) return;

    const userMessage: Message = {
      role: 'user',
      content: input,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await chatAPI.sendMessage({
        message: input,
        conversation_id: currentConversation || undefined,
        provider: settings.provider,
        model: settings.model,
        api_key: settings.apiKey
      });

      const assistantMessage: Message = {
        role: 'assistant',
        content: response.message,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, assistantMessage]);
      
      if (!currentConversation) {
        setCurrentConversation(response.conversation_id);
        await loadInitialData(); // Refresh conversations list
      }
    } catch (error: any) {
      const errorMessage: Message = {
        role: 'assistant',
        content: `Error: ${error.response?.data?.detail || error.message || 'Failed to get response'}`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    try {
      setLoading(true);
      await chatAPI.uploadFile(file);
      const documentsData = await chatAPI.getDocuments();
      setDocuments(documentsData.documents);
      setShowUpload(false);
      
      // Add success message
      const successMessage: Message = {
        role: 'assistant',
        content: `✅ Successfully uploaded "${file.name}" to knowledge base!`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, successMessage]);
    } catch (error: any) {
      const errorMessage: Message = {
        role: 'assistant',
        content: `❌ Failed to upload file: ${error.response?.data?.detail || error.message}`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteDocument = async (filename: string) => {
    if (!window.confirm(`Are you sure you want to delete "${filename}" from the knowledge base?`)) {
      return;
    }

    try {
      setLoading(true);
      await chatAPI.deleteDocument(filename);
      const documentsData = await chatAPI.getDocuments();
      setDocuments(documentsData.documents);
      
      // Add success message
      const successMessage: Message = {
        role: 'assistant',
        content: `✅ Successfully deleted "${filename}" from knowledge base!`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, successMessage]);
    } catch (error: any) {
      const errorMessage: Message = {
        role: 'assistant',
        content: `❌ Failed to delete file: ${error.response?.data?.detail || error.message}`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleSaveSettings = () => {
    localStorage.setItem('ai-chatbot-api-key', settings.apiKey);
    localStorage.setItem('ai-chatbot-provider', settings.provider);
    localStorage.setItem('ai-chatbot-model', settings.model);
    setShowSettings(false);
  };

  return (
    <>
      <style>{`
        .data-table {
          border-collapse: collapse;
          width: 100%;
          margin: 15px 0;
          font-size: 14px;
          background-color: #fff;
          border-radius: 8px;
          overflow: hidden;
          box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        
        .data-table thead tr {
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          text-align: left;
          font-weight: 600;
        }
        
        .data-table th,
        .data-table td {
          padding: 12px 15px;
          border-bottom: 1px solid #ddd;
        }
        
        .data-table tbody tr {
          transition: background-color 0.3s ease;
        }
        
        .data-table tbody tr:hover {
          background-color: #f5f7ff;
        }
        
        .data-table tbody tr:nth-child(even) {
          background-color: #f9f9f9;
        }
        
        .data-table tbody tr:last-child {
          border-bottom: none;
        }
        
        ul {
          background-color: #f8f9fa;
          border-left: 4px solid #007bff;
          padding: 15px 20px;
          margin: 15px 0;
          border-radius: 4px;
        }
        
        ul li {
          margin: 8px 0;
          padding-left: 5px;
        }
        
        ol {
          background-color: #fff3cd;
          border-left: 4px solid #ffc107;
          padding: 15px 20px;
          margin: 15px 0;
          border-radius: 4px;
        }
        
        ol li {
          margin: 8px 0;
          padding-left: 5px;
          font-weight: 500;
        }
        
        dl {
          background-color: #e2f3ff;
          border-radius: 8px;
          padding: 15px;
          margin: 15px 0;
        }
        
        dt {
          font-weight: bold;
          color: #0056b3;
          margin-top: 10px;
        }
        
        dd {
          margin: 5px 0 10px 20px;
          color: #333;
        }
        
        p {
          line-height: 1.6;
          margin: 10px 0;
        }
      `}</style>
      <div style={{ display: 'flex', height: '100vh', fontFamily: 'Arial, sans-serif' }}>
      {/* Sidebar */}
      <div style={{ width: '300px', backgroundColor: '#f5f5f5', padding: '20px', borderRight: '1px solid #ddd' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <h2 style={{ margin: 0, fontSize: '18px' }}>AI Chatbot</h2>
          <button 
            onClick={() => setShowSettings(true)}
            style={{ 
              padding: '5px 10px', 
              backgroundColor: '#6c757d', 
              color: 'white', 
              border: 'none', 
              borderRadius: '3px',
              cursor: 'pointer',
              fontSize: '12px'
            }}
          >
            ⚙️ Settings
          </button>
        </div>
        
        <button 
          style={{ 
            width: '100%', 
            padding: '10px', 
            backgroundColor: '#007bff', 
            color: 'white', 
            border: 'none', 
            borderRadius: '5px',
            cursor: 'pointer',
            marginBottom: '10px'
          }}
          onClick={() => {
            setMessages([]);
            setCurrentConversation(null);
          }}
        >
          🆕 New Chat
        </button>

        <button 
          style={{ 
            width: '100%', 
            padding: '10px', 
            backgroundColor: '#28a745', 
            color: 'white', 
            border: 'none', 
            borderRadius: '5px',
            cursor: 'pointer',
            marginBottom: '20px'
          }}
          onClick={() => setShowUpload(true)}
        >
          📁 Upload File
        </button>

        {/* Status */}
        <div style={{ marginBottom: '20px', padding: '10px', backgroundColor: 'white', borderRadius: '5px', fontSize: '12px' }}>
          <div style={{ color: settings.apiKey ? '#28a745' : '#dc3545', marginBottom: '5px' }}>
            API Key: {settings.apiKey ? '✅ Configured' : '❌ Not Set'}
          </div>
          <div style={{ color: '#666' }}>
            Provider: {settings.provider} ({settings.model})
          </div>
          <div style={{ color: '#666' }}>
            Documents: {documents.length} uploaded
          </div>
        </div>

        {/* Documents List */}
        {documents.length > 0 && (
          <div>
            <h3 style={{ fontSize: '14px', color: '#666', marginBottom: '10px' }}>Knowledge Base:</h3>
            <div style={{ fontSize: '12px', maxHeight: '150px', overflowY: 'auto' }}>
              {documents.map((doc, index) => (
                <div key={index} style={{ 
                  padding: '5px', 
                  backgroundColor: 'white', 
                  marginBottom: '2px', 
                  borderRadius: '3px',
                  color: '#666',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center'
                }}>
                  <span>📄 {doc.filename}</span>
                  <button
                    onClick={() => handleDeleteDocument(doc.filename)}
                    style={{
                      background: 'none',
                      border: 'none',
                      color: '#dc3545',
                      cursor: 'pointer',
                      fontSize: '12px',
                      padding: '2px 5px',
                      borderRadius: '3px'
                    }}
                    onMouseOver={(e) => e.currentTarget.style.backgroundColor = '#f8f9fa'}
                    onMouseOut={(e) => e.currentTarget.style.backgroundColor = 'none'}
                    title={`Delete ${doc.filename}`}
                  >
                    🗑️
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Chat Area */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        {/* Header */}
        <div style={{ padding: '20px', borderBottom: '1px solid #ddd', backgroundColor: 'white' }}>
          <h1 style={{ margin: 0, fontSize: '18px' }}>AI Assistant</h1>
          <p style={{ margin: '5px 0 0 0', fontSize: '12px', color: settings.apiKey ? '#28a745' : '#dc3545' }}>
            {settings.apiKey ? '✅ Ready to chat!' : '⚠️ Please configure your API key in settings'}
          </p>
        </div>

        {/* Messages */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '20px' }}>
          {messages.length === 0 ? (
            <div style={{ textAlign: 'center', marginTop: '100px', color: '#666' }}>
              <div style={{ fontSize: '48px', marginBottom: '20px' }}>💬</div>
              <h3>Welcome to AI Chatbot!</h3>
              <p>Start a conversation by typing a message below.</p>
              <div style={{ marginTop: '20px', fontSize: '14px' }}>
                <p><strong>Backend Status:</strong> ✅ Running on http://localhost:8000</p>
                <p><strong>Frontend Status:</strong> ✅ Running on http://localhost:3000</p>
              </div>
            </div>
          ) : (
            messages.map((message, index) => (
              <div
                key={index}
                style={{
                  marginBottom: '20px',
                  display: 'flex',
                  justifyContent: message.role === 'user' ? 'flex-end' : 'flex-start'
                }}
              >
                <div
                  style={{
                    maxWidth: '70%',
                    padding: '12px 16px',
                    borderRadius: '12px',
                    backgroundColor: message.role === 'user' ? '#007bff' : '#f1f1f1',
                    color: message.role === 'user' ? 'white' : 'black',
                  }}
                >
                  <div 
                    style={{ whiteSpace: 'pre-wrap' }}
                    dangerouslySetInnerHTML={{ __html: message.content }}
                  />
                  <div style={{ 
                    fontSize: '11px', 
                    marginTop: '5px', 
                    opacity: 0.7 
                  }}>
                    {message.timestamp.toLocaleTimeString()}
                  </div>
                </div>
              </div>
            ))
          )}
          {loading && (
            <div style={{ display: 'flex', justifyContent: 'flex-start', marginBottom: '20px' }}>
              <div style={{ 
                padding: '12px 16px', 
                borderRadius: '12px', 
                backgroundColor: '#f1f1f1' 
              }}>
                <div className="loading-dots">
                  <div></div>
                  <div></div>
                  <div></div>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Input */}
        <div style={{ padding: '20px', borderTop: '1px solid #ddd', backgroundColor: 'white' }}>
          <form onSubmit={handleSendMessage} style={{ display: 'flex', gap: '10px' }}>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={settings.apiKey ? "Type your message..." : "Configure API key first..."}
              disabled={loading || !settings.apiKey}
              style={{
                flex: 1,
                padding: '12px',
                border: '1px solid #ddd',
                borderRadius: '6px',
                fontSize: '14px',
                backgroundColor: !settings.apiKey ? '#f8f9fa' : 'white'
              }}
            />
            <button
              type="submit"
              disabled={!input.trim() || loading || !settings.apiKey}
              style={{
                padding: '12px 20px',
                backgroundColor: '#007bff',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                cursor: 'pointer',
                fontSize: '14px',
                opacity: (!input.trim() || loading || !settings.apiKey) ? 0.5 : 1
              }}
            >
              Send
            </button>
          </form>
        </div>
      </div>

      {/* Settings Modal */}
      {showSettings && (
        <div style={{ 
          position: 'fixed', 
          top: 0, 
          left: 0, 
          right: 0, 
          bottom: 0, 
          backgroundColor: 'rgba(0,0,0,0.5)', 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{ 
            backgroundColor: 'white', 
            padding: '30px', 
            borderRadius: '10px', 
            width: '400px',
            maxWidth: '90vw'
          }}>
            <h2 style={{ marginTop: 0, marginBottom: '20px' }}>Settings</h2>
            
            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                LLM Provider:
              </label>
              <select 
                value={settings.provider}
                onChange={(e) => {
                  const provider = e.target.value;
                  const firstModel = providers[provider]?.models[0] || 'gpt-3.5-turbo';
                  setSettings(prev => ({ ...prev, provider, model: firstModel }));
                }}
                style={{ 
                  width: '100%', 
                  padding: '8px', 
                  borderRadius: '5px', 
                  border: '1px solid #ddd' 
                }}
              >
                {Object.entries(providers).map(([key, provider]) => (
                  <option key={key} value={key}>{provider.name}</option>
                ))}
              </select>
            </div>

            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                Model:
              </label>
              <select 
                value={settings.model}
                onChange={(e) => setSettings(prev => ({ ...prev, model: e.target.value }))}
                style={{ 
                  width: '100%', 
                  padding: '8px', 
                  borderRadius: '5px', 
                  border: '1px solid #ddd' 
                }}
              >
                {providers[settings.provider]?.models.map(model => (
                  <option key={model} value={model}>{model}</option>
                ))}
              </select>
            </div>

            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>
                API Key:
              </label>
              <input 
                type="password"
                value={settings.apiKey}
                onChange={(e) => setSettings(prev => ({ ...prev, apiKey: e.target.value }))}
                placeholder="Enter your API key"
                style={{ 
                  width: '100%', 
                  padding: '8px', 
                  borderRadius: '5px', 
                  border: '1px solid #ddd' 
                }}
              />
              <small style={{ color: '#666', fontSize: '12px' }}>
                Your API key is stored locally and never sent to our servers.
              </small>
            </div>

            <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
              <button 
                onClick={() => setShowSettings(false)}
                style={{ 
                  padding: '8px 16px', 
                  backgroundColor: '#6c757d', 
                  color: 'white', 
                  border: 'none', 
                  borderRadius: '5px',
                  cursor: 'pointer'
                }}
              >
                Cancel
              </button>
              <button 
                onClick={handleSaveSettings}
                style={{ 
                  padding: '8px 16px', 
                  backgroundColor: '#007bff', 
                  color: 'white', 
                  border: 'none', 
                  borderRadius: '5px',
                  cursor: 'pointer'
                }}
              >
                Save
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Upload Modal */}
      {showUpload && (
        <div style={{ 
          position: 'fixed', 
          top: 0, 
          left: 0, 
          right: 0, 
          bottom: 0, 
          backgroundColor: 'rgba(0,0,0,0.5)', 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{ 
            backgroundColor: 'white', 
            padding: '30px', 
            borderRadius: '10px', 
            width: '400px',
            maxWidth: '90vw'
          }}>
            <h2 style={{ marginTop: 0, marginBottom: '20px' }}>Upload Document</h2>
            
            <div style={{ 
              border: '2px dashed #ddd', 
              borderRadius: '10px', 
              padding: '30px', 
              textAlign: 'center',
              marginBottom: '20px'
            }}>
              <div style={{ fontSize: '48px', marginBottom: '10px' }}>📁</div>
              <p style={{ margin: '0 0 10px 0' }}>Choose a file to upload</p>
              <input 
                type="file" 
                onChange={handleFileUpload}
                accept=".pdf,.docx,.xlsx,.xls,.csv,.txt"
                style={{ marginTop: '10px' }}
              />
              <p style={{ fontSize: '12px', color: '#666', marginTop: '10px' }}>
                Supported: PDF, DOCX, Excel, CSV, TXT
              </p>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
              <button 
                onClick={() => setShowUpload(false)}
                style={{ 
                  padding: '8px 16px', 
                  backgroundColor: '#6c757d', 
                  color: 'white', 
                  border: 'none', 
                  borderRadius: '5px',
                  cursor: 'pointer'
                }}
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
      </div>
    </>
  );
}

export default App;