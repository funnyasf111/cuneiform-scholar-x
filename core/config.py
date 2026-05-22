from pydantic_settings import BaseSettings
class Settings(BaseSettings):
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "password"
    QDRANT_URL: str = "http://localhost:6333"
    EMBEDDING_MODEL: str = "bge-small-en"
settings = Settings()
