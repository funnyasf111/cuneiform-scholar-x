import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from api.routes import router
from graph.neo4j_client import neo4j_client
from db.qdrant_init import initialize_qdrant_collections
from qdrant_client import AsyncQdrantClient
from core.config import settings
@asynccontextmanager
async def lifespan(app: FastAPI):
    qdrant = AsyncQdrantClient(url=settings.QDRANT_URL)
    for _ in range(5):
        try:
            await neo4j_client.init_constraints()
            await initialize_qdrant_collections(qdrant)
            break
        except Exception as e:
            print(f"DB connection failed: {e}. Retrying...")
            await asyncio.sleep(3)
    yield
    await neo4j_client.close()
    await qdrant.close()
app = FastAPI(title="CuneiformScholar-X", lifespan=lifespan)
app.include_router(router, prefix="/api/v1")
