import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Conversation, Document } from '../types';
import { MessageSquarePlus, Settings as SettingsIcon, Upload, FileText, Trash2 } from 'lucide-react';

interface SidebarProps {
  conversations: Conversation[];
  documents: Document[];
  currentConversation: string | null;
  onSelectConversation: (id: string) => void;
  onNewConversation: () => void;
  onDeleteConversation: (id: string) => void;
  onFileUpload: (file: File) => void;
  onDeleteDocument: (id: string) => void;
  onOpenSettings: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  conversations,
  documents,
  currentConversation,
  onSelectConversation,
  onNewConversation,
  onDeleteConversation,
  onFileUpload,
  onDeleteDocument,
  onOpenSettings
}) => {
  const onDrop = useCallback((acceptedFiles: File[]) => {
    acceptedFiles.forEach(file => onFileUpload(file));
  }, [onFileUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'application/vnd.ms-excel': ['.xls'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'text/plain': ['.txt']
    }
  });

  return (
    <div className="w-80 bg-white border-r border-gray-200 flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">AI Chatbot</h2>
          <button
            onClick={onOpenSettings}
            className="p-2 text-gray-400 hover:text-gray-600 rounded-md"
            title="Settings"
          >
            <SettingsIcon size={20} />
          </button>
        </div>
        
        <button
          onClick={onNewConversation}
          className="w-full flex items-center justify-center px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
        >
          <MessageSquarePlus size={20} className="mr-2" />
          New Chat
        </button>
      </div>

      {/* File Upload */}
      <div className="p-4 border-b border-gray-200">
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-lg p-4 text-center cursor-pointer transition-colors ${
            isDragActive 
              ? 'border-blue-500 bg-blue-50' 
              : 'border-gray-300 hover:border-gray-400'
          }`}
        >
          <input {...getInputProps()} />
          <Upload size={24} className="mx-auto mb-2 text-gray-400" />
          <p className="text-sm text-gray-600">
            {isDragActive ? 'Drop files here' : 'Upload documents'}
          </p>
          <p className="text-xs text-gray-400 mt-1">
            PDF, DOCX, Excel, TXT
          </p>
        </div>
      </div>

      {/* Documents */}
      <div className="p-4 border-b border-gray-200">
        <h3 className="text-sm font-medium text-gray-900 mb-2">Knowledge Base</h3>
        <div className="space-y-1 max-h-32 overflow-y-auto">
          {documents.map(doc => (
            <div key={doc.id} className="flex items-center justify-between p-2 hover:bg-gray-50 rounded">
              <div className="flex items-center min-w-0">
                <FileText size={16} className="text-gray-400 mr-2 flex-shrink-0" />
                <span className="text-sm text-gray-700 truncate" title={doc.filename}>
                  {doc.filename}
                </span>
              </div>
              <button
                onClick={() => onDeleteDocument(doc.id)}
                className="p-1 text-gray-400 hover:text-red-500"
                title="Delete document"
              >
                <Trash2 size={14} />
              </button>
            </div>
          ))}
          {documents.length === 0 && (
            <p className="text-xs text-gray-400">No documents uploaded</p>
          )}
        </div>
      </div>

      {/* Conversations */}
      <div className="flex-1 overflow-y-auto">
        <div className="p-4">
          <h3 className="text-sm font-medium text-gray-900 mb-2">Recent Chats</h3>
          <div className="space-y-1">
            {conversations.map(conversation => (
              <div
                key={conversation.id}
                className={`flex items-center justify-between p-2 rounded cursor-pointer ${
                  currentConversation === conversation.id
                    ? 'bg-blue-50 text-blue-700'
                    : 'hover:bg-gray-50 text-gray-700'
                }`}
                onClick={() => onSelectConversation(conversation.id)}
              >
                <div className="min-w-0 flex-1">
                  <p className="text-sm truncate" title={conversation.preview}>
                    {conversation.preview}
                  </p>
                  <p className="text-xs text-gray-400">
                    {new Date(conversation.updated_at).toLocaleDateString()}
                  </p>
                </div>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    onDeleteConversation(conversation.id);
                  }}
                  className="p-1 text-gray-400 hover:text-red-500 opacity-0 group-hover:opacity-100"
                  title="Delete conversation"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            ))}
            {conversations.length === 0 && (
              <p className="text-xs text-gray-400">No conversations yet</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};