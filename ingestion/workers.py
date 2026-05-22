import httpx, re
from graph.neo4j_client import neo4j_client
def sanitize_atf(raw_text: str) -> list[str]:
    lemmas = []
    for line in raw_text.split('\n'):
        if line.startswith('#') or line.startswith('$') or line.startswith('@'): continue
        clean = re.sub(r'\[.*?\]', '', line)
        clean = re.sub(r'<.*?>', '', clean)
        parts = clean.split('\t')
        if len(parts) > 1 and parts[-1].strip():
            lemmas.extend(parts[-1].strip().split())
    return list(set(lemmas))
async def process_and_store_tablet(data: dict):
    cdli_id = data["cdli_id"]
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(f"https://cdli.ucla.edu/search/archival_view/{cdli_id}")
            response.raise_for_status()
        except httpx.HTTPStatusError: return
    raw_atf = response.text
    if "&P" not in raw_atf and "@tablet" not in raw_atf: return
    clean_lemmas = sanitize_atf(raw_atf)
    if not clean_lemmas: return
    await neo4j_client.upsert_tablet(cdli_id, data["designation"], data["origin_period"], data["genre"], clean_lemmas)
