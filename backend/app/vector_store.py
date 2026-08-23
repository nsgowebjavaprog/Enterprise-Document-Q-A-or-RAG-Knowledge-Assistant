import os

from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

from app.config import settings


def get_embeddings():
    return OpenAIEmbeddings(model=settings.EMBEDDING_MODEL, api_key=settings.OPENAI_API_KEY)


def get_vector_store():
    os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
    return Chroma(
        collection_name="documents",
        embedding_function=get_embeddings(),
        persist_directory=settings.CHROMA_PERSIST_DIR,
    )
