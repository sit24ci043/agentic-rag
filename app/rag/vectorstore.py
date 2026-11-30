

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore

from app.core.config import settings


INDEX_NAME = "industry-agentic-rag-kb"
NAMESPACE = "langgraph-agentic-rag"


embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    encode_kwargs={"normalize_embeddings": True},
)


def get_vectorstore():
    return PineconeVectorStore(
        index_name=INDEX_NAME,
        embedding=embeddings,
        namespace=NAMESPACE,
        pinecone_api_key=settings.PINECONE_API_KEY,
    )


def get_retriever():
    vectorstore = get_vectorstore()

    return vectorstore.as_retriever(
        search_kwargs={"k": 4}
    )
