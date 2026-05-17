import os
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders import TextLoader

def load_file(file_path: str | Path) -> str:
    """
    Load text content from a file using LangChain document loaders.
    Supports .pdf, .txt, and .md files.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    ext = path.suffix.lower()
    
    if ext == ".pdf":
        loader = PyPDFLoader(str(path))
    elif ext in [".txt", ".md", ".mdx"]:
        loader = TextLoader(str(path), encoding="utf-8")
    else:
        raise ValueError(f"Unsupported file extension: {ext}")
        
    docs = loader.load()
    # Combine content from all pages/documents
    return "\n\n".join([doc.page_content for doc in docs])
