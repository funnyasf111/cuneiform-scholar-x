from neo4j import AsyncGraphDatabase, AsyncManagedTransaction
from core.config import settings
class Neo4jClient:
    def __init__(self):
        self.driver = AsyncGraphDatabase.driver(settings.NEO4J_URI, auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD), max_connection_pool_size=50)
    async def close(self): await self.driver.close()
    async def init_constraints(self):
        async with self.driver.session() as session:
            await session.run("CREATE CONSTRAINT tablet_id IF NOT EXISTS FOR (t:Tablet) REQUIRE t.cdli_id IS UNIQUE;")
            await session.run("CREATE CONSTRAINT lemma_id IF NOT EXISTS FOR (l:Lemma) REQUIRE l.name IS UNIQUE;")
    async def upsert_tablet(self, cdli_id: str, designation: str, period: str, genre: str, lemmas: list[str]):
        async with self.driver.session() as session:
            await session.execute_write(self._create_tablet_and_lemmas, cdli_id, designation, period, genre, lemmas)
    @staticmethod
    async def _create_tablet_and_lemmas(tx: AsyncManagedTransaction, cdli_id, designation, period, genre, lemmas):
        query = "MERGE (t:Tablet {cdli_id: $cdli_id}) SET t.designation = $designation, t.period = $period, t.genre = $genre WITH t UNWIND $lemmas AS lemma_name MERGE (l:Lemma {name: lemma_name}) MERGE (t)-[:CONTAINS]->(l)"
        await tx.run(query, cdli_id=cdli_id, designation=designation, period=period, genre=genre, lemmas=lemmas)
    async def get_tablet_subgraph(self, cdli_id: str, depth: int) -> dict:
        async with self.driver.session() as session:
            return await session.execute_read(self._fetch_subgraph, cdli_id, depth)
    @staticmethod
    async def _fetch_subgraph(tx: AsyncManagedTransaction, cdli_id: str, depth: int) -> dict:
        query = "MATCH path = (t:Tablet {cdli_id: $cdli_id})-[*1..$depth]-(n) RETURN nodes(path) AS nodes, relationships(path) AS rels"
        result = await tx.run(query, cdli_id=cdli_id, depth=depth)
        record = await result.single()
        nodes, edges, seen_nodes, seen_edges = [], [], set(), set()
        if record:
            for node in record["nodes"]:
                if node.element_id not in seen_nodes:
                    seen_nodes.add(node.element_id)
                    nodes.append({"id": node.element_id, "label": list(node.labels)[0], "properties": dict(node)})
            for rel in record["rels"]:
                if rel.element_id not in seen_edges:
                    seen_edges.add(rel.element_id)
                    edges.append({"source": rel.start_node.element_id, "target": rel.end_node.element_id, "relationship": rel.type, "properties": dict(rel)})
        return {"nodes": nodes, "edges": edges}
neo4j_client = Neo4jClient()
