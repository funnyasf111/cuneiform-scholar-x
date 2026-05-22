from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models
from core.config import settings
from core.embeddings import get_embedding_dimensions
async def initialize_qdrant_collections(client: AsyncQdrantClient):
    vector_size = get_embedding_dimensions(settings.EMBEDDING_MODEL)
    collections = [{"name": "akkadian_lemmas"}, {"name": "polyphony_dialects"}]
    existing = [c.name for c in (await client.get_collections()).collections]
    for col in collections:
        if col["name"] not in existing:
            await client.create_collection(collection_name=col["name"], vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE))
            await client.create_payload_index(collection_name=col["name"], field_name="period", field_schema=models.PayloadSchemaType.KEYWORD)
            await client.create_payload_index(collection_name=col["name"], field_name="genre", field_schema=models.PayloadSchemaType.KEYWORD)
