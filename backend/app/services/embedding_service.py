from openai import AsyncOpenAI
from app.core.config import settings

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


async def get_embedding(text: str) -> list[float]:
    """Get embedding vector for a text string."""
    # Truncate to avoid token limits (approx 8000 tokens)
    truncated = text[:24000]
    response = await client.embeddings.create(
        model=settings.EMBEDDING_MODEL,
        input=truncated
    )
    return response.data[0].embedding
