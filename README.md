# 🤖 Personal AI Assistant# AI Chatbot with Local Knowledge Base



A full-stack AI chatbot application that allows users to interact with multiple LLM providers using their own documents as a knowledge base. Built with Python FastAPI backend and React frontend.A full-stack AI chatbot application that allows users to interact with multiple LLM providers while leveraging their own document knowledge base locally.



## ✨ Features## 🌟 Features



### 🧠 **AI Capabilities**### Core Functionality

- **Multiple LLM Support**: OpenAI GPT-4 and Anthropic Claude integration- **Multiple LLM Providers**: Support for OpenAI, Anthropic, and more

- **Fact-Based Responses**: Answers strictly based on uploaded documents- **Local Document Processing**: Upload and process PDF, Word, Excel, and text files

- **Smart Formatting**: Automatic table and list formatting for structured data- **Vector Search**: ChromaDB with sentence-transformers for document similarity search

- **Conversation Memory**: Maintains context throughout conversations- **Conversation Memory**: Persistent chat history with smart context management

- **Token Optimization**: Efficient context handling to minimize API costs

### 📄 **Document Processing**

- **Multi-Format Support**: PDF, DOCX, Excel (.xlsx/.xls), CSV, and TXT files### User Experience

- **Vector Search**: ChromaDB-powered semantic search with embeddings- **Intuitive Interface**: User-friendly React frontend

- **Document Management**: Upload, view, and delete documents from knowledge base- **Drag & Drop Upload**: Easy document management

- **Chunk Processing**: Intelligent text splitting for optimal retrieval- **Real-time Chat**: Responsive messaging with typing indicators

- **Settings Management**: Easy provider and model switching

### 🎨 **User Interface**- **Local Privacy**: All processing happens on your machine

- **Professional HTML Tables**: Beautiful formatting for tabular data

- **Responsive Design**: Works on desktop and mobile devices## 🏗️ Architecture

- **Settings Panel**: Configure LLM providers and parameters

- **File Upload**: Drag-and-drop document upload interface```

PersonalAssistantAI/

### 🔧 **Technical Features**├── backend/           # Python FastAPI server

- **Local Processing**: Runs entirely on your machine│   ├── main.py       # API endpoints

- **Persistent Storage**: ChromaDB vector database with conversation history│   ├── models/       # Data models

- **Token Optimization**: Efficient context management│   └── services/     # Business logic

- **Error Handling**: Comprehensive error handling and logging├── frontend/         # React application

│   ├── src/          # Source code

## 🚀 **Quick Start**│   └── public/       # Static assets

└── data/            # Generated at runtime

### Prerequisites    ├── chroma/      # Vector database

- Python 3.11+    ├── conversations/ # Chat history

- Node.js 16+    └── uploads/     # Uploaded files

- OpenAI API key and/or Anthropic API key```



### Installation## 🚀 Quick Start



1. **Clone the repository**### Prerequisites

   ```bash- Python 3.8+

   git clone https://github.com/yourusername/PersonalAssistantAI.git- Node.js 16+

   cd PersonalAssistantAI- API key from OpenAI, Anthropic, or other supported provider

   ```

### Backend Setup

2. **Backend Setup**```bash

   ```bashcd backend

   cd backendpip install -r requirements.txt

   python -m venv .venvpython main.py

   ```

   # Windows

   .venv\Scripts\activate### Frontend Setup

   ```bash

   # macOS/Linuxcd frontend

   source .venv/bin/activatenpm install

   npm start

   pip install -r requirements.txt```

   ```

### Usage

3. **Environment Configuration**1. Open `http://localhost:3000` in your browser

   ```bash2. Click the settings icon to configure your API key

   # Copy the template and add your API keys3. Upload documents to build your knowledge base

   cp .env.template .env4. Start chatting with AI assistance based on your documents

   

   # Edit .env file with your API keys:## 🔧 Configuration

   # OPENAI_API_KEY=your_openai_api_key_here

   # ANTHROPIC_API_KEY=your_anthropic_api_key_here### Environment Variables (Optional)

   ``````bash

# Backend (.env in backend/)

4. **Frontend Setup**OPENAI_API_KEY=your_openai_key

   ```bashANTHROPIC_API_KEY=your_anthropic_key

   cd ../frontend

   npm install# Frontend (.env in frontend/)

   ```REACT_APP_API_URL=http://localhost:8000

```

### Running the Application

### Supported LLM Providers

1. **Start the Backend** (Terminal 1)- **OpenAI**: GPT-4, GPT-4 Turbo, GPT-3.5 Turbo

   ```bash- **Anthropic**: Claude 3 (Opus, Sonnet, Haiku)

   cd backend

   .venv\Scripts\activate  # Windows### Supported File Types

   # source .venv/bin/activate  # macOS/Linux- PDF documents

   python main.py- Microsoft Word (.docx)

   ```- Excel spreadsheets (.xlsx, .xls)

   Backend will run on: `http://localhost:8000`- Plain text files (.txt)



2. **Start the Frontend** (Terminal 2)## 💡 Key Features Explained

   ```bash

   cd frontend### Document Processing

   npm start- Files are automatically chunked for optimal retrieval

   ```- Text is extracted and embedded using sentence-transformers

   Frontend will run on: `http://localhost:3000`- ChromaDB provides fast similarity search

- Supports multiple file formats with intelligent parsing

3. **Open your browser** and navigate to `http://localhost:3000`

### Conversation Memory

## 📖 **Usage Guide**- Persistent storage of chat history

- Smart context summarization to manage token limits

### 📤 **Uploading Documents**- Conversation-based organization

1. Click the "📁 Upload Document" button- Full chat history export/import

2. Select or drag-and-drop supported files (PDF, DOCX, Excel, CSV, TXT)

3. Documents are processed and added to the vector database### Token Optimization

4. View uploaded documents in the sidebar- Automatic context truncation for long conversations

- Document relevance scoring to include only pertinent information

### 💬 **Chat Interface**- Conversation summarization for memory efficiency

1. Type your questions in the chat input- Configurable context window management

2. The AI will respond based only on uploaded documents

3. Responses are formatted with tables and lists when appropriate## 🛠️ Development

4. Conversations are automatically saved

### Backend Development

### ⚙️ **Settings Configuration**The FastAPI backend provides:

1. Click the "⚙️ Settings" button- RESTful API endpoints

2. Configure LLM provider (OpenAI or Anthropic)- Document processing pipeline

3. Set model parameters (temperature, max tokens)- Vector database management

4. API keys are stored locally in your browser- LLM provider integrations

- Memory management services

### 🗑️ **Document Management**

- View all uploaded documents with chunk counts### Frontend Development

- Delete documents (removes both file and vector embeddings)The React frontend features:

- Upload new versions or additional documents anytime- TypeScript for type safety

- Tailwind CSS for styling

## 🏗️ **Architecture**- Modular component architecture

- Real-time chat interface

### Backend (Python FastAPI)- File upload with progress tracking

```

backend/## 📁 Project Structure

├── main.py                 # FastAPI application entry point

├── services/### Backend Services

│   ├── llm_service.py     # LLM provider integration- `LLMService`: Handles communication with LLM providers

│   ├── document_service.py # Document processing & vector search- `DocumentService`: Processes and indexes uploaded files

│   └── memory_service.py   # Conversation memory management- `MemoryService`: Manages conversation history and context

├── models/

│   └── chat_models.py     # Pydantic data models### Frontend Components

└── requirements.txt       # Python dependencies- `ChatWindow`: Main chat interface

```- `Sidebar`: Navigation and file management

- `Settings`: Provider and model configuration

### Frontend (React TypeScript)- `MessageBubble`: Individual message display

```

frontend/## 🔒 Privacy & Security

├── src/

│   ├── App.tsx           # Main application component- All processing happens locally on your machine

│   ├── services/- API keys are stored in your browser's local storage

│   │   └── api.ts        # API communication- Documents never leave your computer

│   └── types.ts          # TypeScript type definitions- No data is sent to external services except LLM API calls

├── public/               # Static assets- ChromaDB runs entirely offline

└── package.json         # Node.js dependencies

```## 🤝 Contributing



### Data StorageThis is a self-contained project designed for personal use. Feel free to modify and extend based on your needs.

```

backend/data/## 📄 License

├── chroma/              # ChromaDB vector database

├── uploads/             # Uploaded document filesThis project is provided as-is for personal and educational use.

└── conversations/       # Conversation history (JSON)

```## 🆘 Troubleshooting



## 🔧 **Configuration**### Common Issues

1. **API Key Not Working**: Ensure your API key is correctly entered in settings

### Environment Variables2. **File Upload Fails**: Check file format is supported and file isn't corrupted

- `OPENAI_API_KEY`: Your OpenAI API key3. **No Response from AI**: Verify backend is running and API key is valid

- `ANTHROPIC_API_KEY`: Your Anthropic API key4. **Documents Not Found**: Ensure files are fully processed before querying



### Supported File Formats### Getting Help

- **PDF**: `.pdf` (using PyPDF2)- Check console logs in browser developer tools

- **Word**: `.docx` (using python-docx)- Review backend logs for API errors

- **Excel**: `.xlsx`, `.xls` (using pandas)- Verify file formats are supported

- **CSV**: `.csv` (using pandas)- Ensure all dependencies are installed

- **Text**: `.txt` (plain text)

## 🎯 Roadmap

### LLM Models

- **OpenAI**: GPT-4o-mini (default)Future enhancements might include:

- **Anthropic**: Claude-3-5-sonnet-20241022 (default)- Additional LLM provider support

- More file format support

## 🛠️ **Development**- Advanced document preprocessing

- Conversation export/import

### Adding New File Types- Multi-user support

1. Update `document_service.py` with new extraction method- API rate limiting

2. Add file extension to supported formats- Enhanced token optimization
3. Test with sample files

### Adding New LLM Providers
1. Create new provider class in `llm_service.py`
2. Update provider configuration
3. Add to frontend settings panel

### Customizing Responses
- Modify system prompts in `llm_service.py`
- Adjust similarity thresholds for document retrieval
- Update formatting rules for tables and lists

## 🐛 **Troubleshooting**

### Common Issues
1. **Import Errors**: Make sure virtual environment is activated
2. **API Key Errors**: Check `.env` file configuration
3. **Port Conflicts**: Ensure ports 3000 and 8000 are available
4. **File Upload Fails**: Check file format and size limits

### Logs and Debugging
- Backend logs appear in terminal running `python main.py`
- Frontend errors visible in browser developer console
- Document processing logs show file extraction details

## 🤝 **Contributing**

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 **Acknowledgments**

- **ChromaDB** for vector database functionality
- **Sentence-Transformers** for text embeddings
- **FastAPI** for the backend framework
- **React** for the frontend framework
- **OpenAI** and **Anthropic** for LLM APIs

## 📊 **Project Status**

- ✅ Core functionality complete
- ✅ Multi-format document support
- ✅ Professional HTML formatting
- ✅ Document management
- ✅ Fact-based responses only
- ✅ Production ready

---

**Built with ❤️ for local AI assistance**