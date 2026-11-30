# Enterprise IT Support Agentic RAG Copilot

An AI-powered enterprise support assistant that answers questions using private knowledge bases and automatically falls back to web search when retrieved information is insufficient.

Built using **LangGraph, LangChain, Groq, Pinecone, Tavily, FastAPI, and JavaScript**.

## Overview

Traditional Retrieval-Augmented Generation (RAG) systems rely primarily on retrieved documents. However, retrieved information may sometimes be incomplete or irrelevant.

This project addresses that limitation through an **Agentic RAG architecture** that evaluates retrieved evidence and dynamically decides whether to answer using private knowledge or perform an external web search.

Users can also upload their own PDF documents, which are processed and added to the vector database for question answering.

## Key Features

- **Agentic RAG Workflow:** Uses LangGraph to coordinate retrieval, grading, routing, and answer generation.
- **Intelligent Query Routing:** Determines whether a question should be answered directly or through knowledge retrieval.
- **Private Knowledge Retrieval:** Retrieves relevant document chunks from Pinecone.
- **Evidence Grading:** Evaluates whether retrieved knowledge is sufficient to answer the question.
- **Automatic Web Search Fallback:** Uses Tavily when private knowledge retrieval provides insufficient evidence.
- **Web Evidence Grading:** Evaluates web search results before generating an answer.
- **PDF Upload and Ingestion:** Allows users to upload PDF documents and add their content to the knowledge base.
- **Interactive Chat Interface:** Provides a browser-based interface for asking questions and viewing answers.
- **Audit Logging:** Records interaction timestamps, sources, processing status, and response duration.

## System Architecture

```mermaid
flowchart TD
    A[User Question] --> B[Query Router]
    B -->|Direct| C[Direct Response]
    B -->|Knowledge Retrieval| D[Pinecone Retrieval]
    D --> E[KB Evidence Grader]
    E -->|Good Evidence| F[Generate Answer]
    E -->|Weak Evidence| G[Tavily Web Search]
    G --> H[Web Evidence Grader]
    H -->|Good Evidence| F
    H -->|Weak Evidence| I[Query Refinement / Retry]
    I --> G
    F --> J[Response to User]
    C --> J
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python, JavaScript |
| Agent Orchestration | LangGraph |
| LLM Framework | LangChain |
| Language Model | Groq API – GPT-OSS-20B |
| Vector Database | Pinecone |
| Embedding Model | Sentence Transformers – all-MiniLM-L6-v2 |
| Web Search | Tavily |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| PDF Processing | PyPDF |
| Server | Uvicorn |

## Project Structure

```text
Agentic-RAG-Project/
│
├── app/
│   ├── api/
│   │   └── routes.py
│   ├── core/
│   │   └── config.py
│   ├── rag/
│   │   ├── state.py
│   │   ├── vectorstore.py
│   │   ├── ingestion.py
│   │   └── workflow.py
│   ├── services/
│   │   └── audit.py
│   └── main.py
│
├── data/
├── uploads/
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── tests/
├── Agentic_RAG.ipynb
├── requirements.txt
├── run.py
├── .env
├── .gitignore
├── README.md
└── LICENSE
```

## How It Works

1. The user submits a question through the web interface.
2. The query router determines the appropriate processing path.
3. For knowledge-based queries, Pinecone retrieves relevant document chunks.
4. The KB grader evaluates the retrieved evidence.
5. If the evidence is sufficient, the system generates an answer using the private knowledge base.
6. If the evidence is insufficient, Tavily searches the web for additional information.
7. The web grader evaluates the search results.
8. The workflow generates a response using the accepted evidence or follows its configured retry/insufficient-evidence path.
9. The answer and its source are displayed in the chat interface.

## PDF Knowledge Ingestion

Users can upload PDF documents through the application.

The ingestion pipeline:

1. Validates the uploaded PDF.
2. Extracts text using PyPDF.
3. Splits the document into chunks using RecursiveCharacterTextSplitter.
4. Uses a chunk size of 1,000 characters with 150-character overlap.
5. Generates embeddings using Sentence Transformers.
6. Stores document chunks and source metadata in Pinecone.

Uploaded documents can then be queried through the chat interface.

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/sit24ci043/agentic-rag.git
cd agentic-rag
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
PINECONE_API_KEY=your_pinecone_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Never commit API keys or the `.env` file to GitHub.

### 5. Run the application

```bash
python run.py
```

Open the application at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Loads the web application |
| GET | `/health` | Application health check |
| POST | `/api/ask` | Processes a user question |
| POST | `/api/upload` | Uploads and ingests a PDF |

## Environment Configuration

The application requires the following external services:

- Groq API for language model inference.
- Pinecone API for vector storage and retrieval.
- Tavily API for web search.

The Pinecone index and namespace must be configured to match the application settings.

## Deployment

The application is being prepared for deployment using **DigitalOcean App Platform**.

Deployment configuration will include:

- GitHub repository integration.
- Environment variables configured securely in DigitalOcean.
- Production server binding and port configuration.
- Public application URL.

## Future Enhancements

- Conversation history and session management.
- User authentication and role-based access.
- Advanced document management and deletion.
- Improved evaluation and observability.
- Automated testing and deployment.
- Persistent audit storage.

## Author

**Subhashini V S**

B.E. Computer Science and Engineering (IoT)

GitHub: [sit24ci043](https://github.com/sit24ci043)

LinkedIn: [Subhashini V S](https://www.linkedin.com/in/subhashini-v-s-bb035831b/)

---

*Enterprise IT Support Agentic RAG Copilot – Combining private knowledge retrieval with intelligent web search through agentic workflows.*