from fastapi import APIRouter, HTTPException, BackgroundTasks
import asyncio
from api.schemas import TabletIngestionRequest, GraphSubgraphResponse
from ingestion.workers import process_and_store_tablet
from graph.neo4j_client import neo4j_client
router = APIRouter()
@router.post("/ingest", status_code=202)
async def ingest_tablet(request: TabletIngestionRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(process_and_store_tablet, request.model_dump())
    return {"message": "Ingestion queued", "cdli_id": request.cdli_id}
@router.get("/graph/subgraph/{cdli_id}", response_model=GraphSubgraphResponse)
async def get_divergence_subgraph(cdli_id: str, depth: int = 2):
    if depth > 4: raise HTTPException(status_code=400, detail="Max depth restricted to 4.")
    subgraph = await neo4j_client.get_tablet_subgraph(cdli_id, depth)
    if not subgraph["nodes"]: raise HTTPException(status_code=404, detail="Tablet not found.")
    return subgraph
