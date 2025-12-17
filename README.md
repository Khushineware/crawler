# URL-Based RAG Chatbot

A full-stack web application that converts any website into a context-aware AI chatbot using a Retrieval-Augmented Generation (RAG) pipeline.

## Features

- **Auto Website Crawling**: Automatically discovers and indexes all pages from a target website
- **Vector Search**: Uses OpenAI embeddings and FAISS for semantic search
- **Context-Aware Chat**: AI understands follow-up questions using conversation history
- **Source Citations**: Every answer includes links to the exact pages used
- **Beautiful UI**: Modern, responsive design with light/dark mode support
- **Real-time Progress**: Animated indexing progress with live status updates

## Tech Stack

### Frontend
- **Next.js 15** (App Router)
- **React** with TypeScript
- **Tailwind CSS** for styling
- **Framer Motion** for animations
- **Shadcn/UI** components

### Backend
- **FastAPI** (Python)
- **Playwright** for web crawling
- **OpenAI** for embeddings and LLM
- **FAISS** for vector database
- **LangChain** for RAG pipeline

## Prerequisites

- Node.js 18+ and npm/bun
- Python 3.12+
- OpenAI API key

## Setup Instructions

### 1. Clone and Install Dependencies

```bash
# Install Node.js dependencies
npm install

# Install Python dependencies
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure Environment Variables

Create a `.env` file in the `backend` directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
PYTHON_ENV=development
```

Get your OpenAI API key from: https://platform.openai.com/api-keys

### 3. Run the Application

**Terminal 1 - Start Python Backend:**
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Or use the provided script:
```bash
cd backend
./start.sh  # On Windows: use Git Bash or WSL
```

**Terminal 2 - Start Next.js Frontend:**
```bash
npm run dev
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Usage

1. **Enter a Website URL**: On the landing page, enter the URL of any website you want to create a chatbot for
2. **Wait for Indexing**: The system will crawl the website, extract content, and generate embeddings (this may take 1-5 minutes)
3. **Chat with the AI**: Ask questions about the website content. The AI will answer based only on the indexed information
4. **View Sources**: Each response includes citations linking to the exact pages used

## Project Structure

```
├── src/                      # Next.js frontend
│   ├── app/                  # App router pages
│   │   ├── page.tsx         # Landing page
│   │   ├── indexing/        # Indexing progress page
│   │   └── chat/            # Chat interface
│   ├── components/          # React components
│   └── lib/                 # Utilities and types
│
├── backend/                 # Python backend
│   ├── app/
│   │   ├── main.py         # FastAPI app
│   │   ├── routers/        # API endpoints
│   │   ├── services/       # RAG and vector store
│   │   ├── utils/          # Crawler and text processor
│   │   └── models/         # Pydantic schemas
│   └── storage/            # FAISS indexes
│
└── README.md
```

## API Endpoints

### Crawl Endpoints
- `POST /crawl/start` - Start crawling a website
- `GET /crawl/status/{website_id}` - Get crawl status
- `GET /crawl/info/{website_id}` - Get website info

### Chat Endpoint
- `POST /chat/` - Send a message and get AI response

## Configuration

### Adjust Crawling Limits

In `src/components/landing-hero.tsx`, modify the `maxPages` parameter:

```typescript
body: JSON.stringify({ url, maxPages: 50 }),  // Default: 50 pages
```

### Modify Embedding Model

In `backend/app/services/vector_store.py`:

```python
self.embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",  # Or use "text-embedding-3-large"
    openai_api_key=openai_api_key
)
```

### Change LLM Model

In `backend/app/services/rag_service.py`:

```python
response = self.client.chat.completions.create(
    model="gpt-4o-mini",  # Or use "gpt-4", "gpt-3.5-turbo", etc.
    ...
)
```

## Troubleshooting

### Backend won't start
- Ensure Python 3.12+ is installed
- Activate the virtual environment
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify Playwright browsers are installed: `playwright install chromium`

### Frontend can't connect to backend
- Ensure backend is running on port 8000
- Check CORS settings in `backend/app/main.py`

### Crawling fails
- Some websites block automated crawling
- Check the website's `robots.txt` file
- Increase timeout in `backend/app/utils/crawler.py`

### Out of OpenAI credits
- The app requires OpenAI API credits for embeddings and chat
- Check your usage at: https://platform.openai.com/usage

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
