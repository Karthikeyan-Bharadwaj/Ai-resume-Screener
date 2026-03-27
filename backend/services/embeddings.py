from langchain_google_genai import GoogleGenerativeAIEmbeddings
from config import EMBEDDING_MODEL, require_google_api_key


def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    """Get Google Generative AI Embeddings instance.

    Uses Gemini Embedding 2 Preview for semantic search over resume chunks.

    Returns:
        GoogleGenerativeAIEmbeddings instance.
    """
    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=require_google_api_key(),
    )
