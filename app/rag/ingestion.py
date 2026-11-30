
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.rag.vectorstore import get_vectorstore


def ingest_pdf(
    file_path: str,
    original_filename: str | None = None
):
    """
    Load a PDF, split it into chunks,
    and store the chunks in Pinecone.
    """

    pdf_path = Path(file_path)

    # Validate file
    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {file_path}"
        )

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    # Load PDF
    loader = PyPDFLoader(str(pdf_path))
    documents = loader.load()

    if not documents:
        raise ValueError("The PDF contains no readable text.")

    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        add_start_index=True,
    )

    chunks = text_splitter.split_documents(documents)

    # Add source metadata
    filename = original_filename or pdf_path.name

    for chunk in chunks:
        chunk.metadata["source"] = filename

    # Store chunks in existing Pinecone index
    vectorstore = get_vectorstore()

    ids = vectorstore.add_documents(chunks)

    print(
        f"[Ingestion] File: {filename} | "
        f"Pages: {len(documents)} | "
        f"Chunks: {len(chunks)}"
    )

    return {
        "filename": filename,
        "pages": len(documents),
        "chunks": len(chunks),
        "stored_vectors": len(ids),
    }
