from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
class TabletIngestionRequest(BaseModel):
    model_config = ConfigDict(strict=True)
    cdli_id: str
    designation: str
    origin_period: str
    genre: str
    clean_lemmas: List[str] = Field(..., min_length=1)
    raw_translations: Optional[List[str]] = []
class DriftScoreResponse(BaseModel):
    lemma: str
    modern_translation: str
    drift_score: float = Field(..., ge=0.0, le=1.0)
    is_anomaly: bool
    validation_status: str
    polyphony_rag_hits: Optional[List[str]] = None
class GraphNode(BaseModel):
    id: str
    label: str
    type: str
    properties: dict
class GraphEdge(BaseModel):
    source: str
    target: str
    relationship: str
    properties: dict
class GraphSubgraphResponse(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
