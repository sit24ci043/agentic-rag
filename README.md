# Enterprise IT Support Agentic RAG Copilot

An Agentic Retrieval-Augmented Generation (RAG) system that answers user questions using a private knowledge base and automatically falls back to web search when relevant information is unavailable.

The system uses LangGraph to coordinate retrieval, evidence grading, web search, query rewriting, and answer generation.

## Project Overview

Traditional RAG systems retrieve documents and generate answers based on the retrieved context. However, retrieved documents may not always be relevant to the user's question.

This project addresses that limitation by introducing an agentic workflow that evaluates retrieved evidence before generating an answer.

The system can:

- Route user questions to the appropriate processing path.
- Retrieve relevant information from a private knowledge base.
- Evaluate retrieved documents using an LLM-based relevance grader.
- Fall back to web search when private knowledge is insufficient.
- Grade web search results before generating an answer.
- Rewrite queries and retry retrieval when evidence is insufficient.
- Generate answers using the selected evidence source.
- Handle simple greetings and conversational messages directly.

## System Architecture

The current implementation follows this workflow:

1. User submits a question.
2. LangGraph router determines whether it is a simple conversational message or a knowledge-based question.
3. Knowledge-based questions are sent to the Pinecone retriever.
4. The KB grader evaluates the relevance of retrieved documents.
5. If evidence is relevant, the LLM generates an answer using the private knowledge base.
6. If evidence is insufficient, Tavily performs a web search.
7. The web grader evaluates the search results.
8. If web evidence is relevant, the LLM generates an answer using web information.
9. If evidence remains insufficient, the system can rewrite the query and retry within a configured limit.
10. If sufficient evidence is still unavailable, the system returns an insufficient-evidence response.

### Architecture Diagram

```mermaid
flowchart TD
    A[User Question] --> B[LangGraph Router]

    B -->|Simple Conversation| C[Direct Answer]
    B -->|Knowledge Question| D[KB Retrieval]

    D --> E[Pinecone Vector Search]
    E --> F[KB Relevance Grader]

    F -->|Good Evidence| G[Generate KB Answer]
    F -->|Weak Evidence| H[Tavily Web Search]

    H --> I[Web Evidence Grader]

    I -->|Good Evidence| J[Generate Web Answer]
    I -->|Weak Evidence| K{Retry Limit Reached?}

    K -->|No| L[Rewrite Query]
    L --> D

    K -->|Yes| M[Insufficient Evidence Response]

    C --> N[Final Response]
    G --> N
    J --> N
    M --> N
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Agent Workflow | LangGraph |
| LLM Orchestration | LangChain |
| LLM Provider | Groq |
| Embedding Model | Hugging Face Sentence Transformers |
| Embedding Model Name | all-MiniLM-L6-v2 |
| Vector Database | Pinecone |
| Web Search | Tavily |
| Notebook Environment | Google Colab |

## Core Components

### 1. Document Ingestion

- Loads documentation from a source URL.
- Uses LangChain document loaders.
- Splits documents into smaller chunks.
- Uses chunk size of 1000 characters and overlap of 150 characters.

### 2. Embedding Generation

- Uses the Hugging Face `all-MiniLM-L6-v2` model.
- Converts text chunks into numerical vector representations.
- Generates 384-dimensional embeddings.

### 3. Vector Database

- Stores document embeddings in Pinecone.
- Uses cosine similarity for vector search.
- Retrieves the top four relevant documents for a query.

### 4. Intelligent Routing

- Uses an LLM-based router with structured output.
- Directs simple conversations to a direct-answer node.
- Directs substantive questions to the retrieval workflow.

### 5. Evidence Grading

- Uses LLM-based relevance graders.
- Evaluates whether retrieved knowledge-base documents are useful.
- Evaluates whether web search results contain sufficient evidence.

### 6. Web Search Fallback

- Uses Tavily Search.
- Searches the web when the private knowledge base is insufficient.
- Provides external information for answer generation.

### 7. Query Rewriting and Retry

- Rewrites the original question into a more search-friendly query.
- Retries the retrieval workflow.
- Uses a configurable retry limit to prevent endless loops.

### 8. Answer Generation

- Generates answers using the selected evidence source.
- Distinguishes between private knowledge-base answers and web-based answers.
- Returns an insufficient-evidence response when reliable information is unavailable.

## Project Structure

```text
agentic-rag/
│
├── Agentic_RAG.ipynb
├── requirements.txt
├── .gitignore
├── README.md
└── LICENSE
```

## Getting Started

### Prerequisites

- Python
- Google Colab or Jupyter Notebook
- GitHub account
- API keys for Groq, Pinecone, and Tavily

### 1. Clone the Repository

```bash
git clone https://github.com/sit24ci043/agentic-rag.git
```

```bash
cd agentic-rag
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API Keys

The project requires the following API credentials:

- `GROQ_API_KEY`
- `PINECONE_API_KEY`
- `TAVILY_API_KEY`

Configure these securely using environment variables or the notebook's secure input prompts.

Never commit API keys or `.env` files to GitHub.

### 4. Run the Notebook

Open `Agentic_RAG.ipynb` in Google Colab or Jupyter Notebook.

Configure the required API credentials and execute the notebook cells in sequence.

## Current Implementation

The current version demonstrates:

- Private knowledge-base retrieval.
- LLM-based evidence grading.
- Conditional agent routing.
- Web search fallback.
- Query rewriting and bounded retry logic.
- Source-aware answer generation.

## Future Enhancements

The next development phase aims to transform the notebook workflow into a complete user-facing application.

Planned enhancements include:

- Backend API development.
- Interactive frontend interface.
- PDF document upload and ingestion.
- Chat-based user interaction.
- Displaying answer sources and references.
- Error handling and input validation.
- Logging and evaluation.
- Application deployment.

## License

This project is licensed under the Apache License 2.0. See the `LICENSE` file for details.
