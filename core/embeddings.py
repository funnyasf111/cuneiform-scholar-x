import numpy as np
def get_embedding_dimensions(model_name: str) -> int:
    return 384 if "small" in model_name else 768
async def generate_embedding(text: str) -> list[float]:
    # Stub: Replace with actual SentenceTransformer or API call
    return list(np.random.rand(384).astype(float))
