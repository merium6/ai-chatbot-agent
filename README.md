# RAG AI Agent

A full-stack context-aware RAG (Retrieval-Augmented Generation) AI Agent with streaming responses, built with Next.js, FastAPI, and LangChain.

## 🚀 Features

- **Context-aware conversations** with short-term and long-term memory
- **Real-time streaming responses** like ChatGPT
- **RAG pipeline** for document-based question answering
- **Modern chat UI** with Tailwind CSS
- **Vector search** using Pinecone
- **Redis caching** for session management
- **Production-ready** with proper error handling

## 🛠 Tech Stack

### Frontend

- **Next.js 14** (App Router)
- **TypeScript**
- **Tailwind CSS**
- **Zustand** (state management)
- **Lucide React** (icons)

### Backend

- **FastAPI** (Python)
- **LangChain** (RAG pipeline)
- **Pinecone** (vector database)
- **Redis** (session memory)
- **OpenAI API** (GPT-4o + embeddings)

## 📁 Project Structure

```
rag-ai-agent/
├── frontend/                 # Next.js frontend
│   ├── app/
│   │   ├── page.tsx         # Main chat page
│   │   ├── api/chat/        # API route for chat
│   │   └── globals.css      # Global styles
│   ├── components/
│   │   ├── ChatUI.tsx       # Main chat interface
│   │   └── MessageBubble.tsx # Message component
│   ├── store/
│   │   └── chatStore.ts     # Zustand store
│   └── package.json
├── backend/                  # FastAPI backend
│   ├── main.py              # FastAPI app
│   ├── routes/
│   │   └── chat.py          # Chat endpoints
│   ├── services/
│   │   ├── rag_pipeline.py  # RAG pipeline
│   │   └── memory_manager.py # Redis memory
│   ├── utils/
│   │   └── config.py        # Configuration
│   └── requirements.txt
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- **Node.js** 18+ and **npm**
- **Python** 3.10+
- **Redis** server
- **OpenAI API key**
- **Pinecone account** and API key

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd rag-ai-agent
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp ../env.example .env
# Edit .env with your API keys
```

### 3. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Set up environment variables
cp ../env.example .env.local
# Edit .env.local with your configuration
```

### 4. Environment Variables

Create `.env` files in both `backend/` and `frontend/` directories:

```env
# Backend .env
OPENAI_API_KEY=your_openai_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=your_pinecone_environment_here
REDIS_URL=redis://localhost:6379

# Frontend .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 5. Run the Application

**Terminal 1 - Backend:**

```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**

```bash
cd frontend
npm run dev
```

**Terminal 3 - Redis:**

```bash
redis-server
```

### 6. Access the Application

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

## 🔧 Configuration

### OpenAI Setup

1. Get API key from [OpenAI Platform](https://platform.openai.com/api-keys)
2. Add to `.env` file

### Pinecone Setup

1. Create account at [Pinecone](https://www.pinecone.io/)
2. Create a new project and index
3. Get API key and environment
4. Add to `.env` file

### Redis Setup

- **Local:** Install Redis and run `redis-server`
- **Cloud:** Use Redis Cloud or Railway Redis

## 📚 API Endpoints

### Chat Endpoints

- `POST /api/chat` - Send message and get streaming response
- `GET /api/chat/history/{session_id}` - Get chat history
- `DELETE /api/chat/history/{session_id}` - Clear chat history
- `POST /api/chat/documents` - Add documents to vector store
- `GET /api/chat/session/{session_id}` - Get session info

### Health Check

- `GET /` - Basic health check
- `GET /health` - Detailed health check with service status

## 🧠 How It Works

1. **User sends message** → Frontend captures input
2. **Message sent to backend** → FastAPI receives request
3. **RAG pipeline activated**:
   - Query embedded using `text-embedding-3-large`
   - Pinecone searched for relevant documents
   - Context combined with chat history
4. **GPT-4o generates response** → Streamed back to frontend
5. **Memory updated** → New messages stored in Redis
6. **Response displayed** → Real-time streaming in chat UI

## 🚀 Deployment

### Frontend (Vercel)

1. Connect GitHub repository to Vercel
2. Set environment variables in Vercel dashboard
3. Deploy automatically on push

### Backend (Railway/Render)

1. Connect repository to Railway/Render
2. Set environment variables
3. Deploy with `uvicorn main:app --host 0.0.0.0 --port $PORT`

### Database Services

- **Pinecone:** Use cloud-hosted free tier
- **Redis:** Use Redis Cloud or Railway Redis

## 🔍 Development

### Adding Documents

Use the `/api/chat/documents` endpoint to add documents:

```bash
curl -X POST "http://localhost:8000/api/chat/documents" \
  -H "Content-Type: application/json" \
  -d '{
    "documents": ["Your document content here..."],
    "metadatas": [{"source": "document1"}]
  }'
```

### Customizing the RAG Pipeline

Edit `backend/services/rag_pipeline.py` to modify:

- Retrieval parameters
- LLM settings
- Memory configuration
- Embedding model

## 🐛 Troubleshooting

### Common Issues

1. **Redis connection failed**

   - Ensure Redis server is running
   - Check `REDIS_URL` in environment variables

2. **Pinecone index not found**

   - Verify Pinecone credentials
   - Check index name and environment

3. **OpenAI API errors**

   - Verify API key is valid
   - Check billing and usage limits

4. **CORS errors**
   - Ensure frontend URL is in CORS origins
   - Check `NEXT_PUBLIC_API_URL` matches backend URL

### Logs

- **Backend:** Check terminal output for FastAPI logs
- **Frontend:** Check browser console and network tab

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For issues and questions:

- Check the troubleshooting section
- Open an issue on GitHub
- Review the API documentation at `/docs`
