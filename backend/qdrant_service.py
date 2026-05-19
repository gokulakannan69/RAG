import os
from qdrant_client import QdrantClient
from qdrant_client.http import models
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings

# Qdrant client path config
QDRANT_PATH = "qdrant_db"
COLLECTION_NAME = "corporate_kb"

_client = None
_embeddings = None

def get_qdrant_client() -> QdrantClient:
    global _client
    if _client is None:
        # File-based local persistent Qdrant for 100% operational success
        _client = QdrantClient(path=QDRANT_PATH)
    return _client

def get_embeddings():
    global _embeddings
    if _embeddings is None:
        # Check if OpenAI is active, otherwise fallback to local high-performance FastEmbed
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key:
            try:
                from langchain_openai import OpenAIEmbeddings
                _embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
                print("[QDRANT] Initialized OpenAI Embeddings.")
            except Exception as e:
                print(f"[QDRANT] Failed to initialize OpenAI Embeddings ({e}). Falling back to FastEmbed.")
                _embeddings = FastEmbedEmbeddings(model_name="BAAI/bge-small-en-v1.5")
        else:
            _embeddings = FastEmbedEmbeddings(model_name="BAAI/bge-small-en-v1.5")
            print("[QDRANT] Initialized local FastEmbed BAAI/bge-small-en-v1.5 embeddings.")
    return _embeddings

def setup_qdrant_collection():
    client = get_qdrant_client()
    
    # FastEmbed uses 384 dimensions; OpenAI text-embedding-3-small uses 1536.
    # We'll determine vector size dynamically based on the model in use!
    emb = get_embeddings()
    dummy_text = "test query"
    vector_size = len(emb.embed_query(dummy_text))
    
    if client.collection_exists(COLLECTION_NAME):
        print(f"[QDRANT] Collection '{COLLECTION_NAME}' exists. Resetting to ensure clean architecture.")
        client.delete_collection(COLLECTION_NAME)
        
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE),
    )
    print(f"[QDRANT] Created collection '{COLLECTION_NAME}' with vector dimensions: {vector_size}")

def add_document_chunks_to_qdrant(chunks, allowed_role: str, category: str):
    """
    Chunks: list of text strings or LangChain Document chunks.
    allowed_role: Role name restriction.
    """
    client = get_qdrant_client()
    emb = get_embeddings()
    
    texts = [c.page_content if hasattr(c, 'page_content') else str(c) for c in chunks]
    if not texts:
        return
        
    embeddings_list = emb.embed_documents(texts)
    
    points = []
    for idx, (text, vector) in enumerate(zip(texts, embeddings_list)):
        # Generate unique incremental ID
        point_id = hash(f"{text}_{allowed_role}_{idx}") & 0xFFFFFFFF
        
        points.append(
            models.PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "content": text,
                    # STRICT REQUIREMENT: payload allowed_role
                    "allowed_role": allowed_role,
                    "category": category,
                    "chunk_idx": idx
                }
            )
        )
        
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )
    print(f"[QDRANT] Upserted {len(points)} chunks with allowed_role='{allowed_role}'.")

def query_rag_qdrant(query: str, user_role: str, limit: int = 3):
    """
    STRICTLY retrieve documents where allowed_role == user_role.
    Enforces cross-role isolation at the vector database level.
    """
    client = get_qdrant_client()
    emb = get_embeddings()
    
    query_vector = emb.embed_query(query)
    
    # STRICT METADATA FILTERING REQUIREMENT:
    # allowed_role == user_role
    search_filter = models.Filter(
        must=[
            models.FieldCondition(
                key="allowed_role",
                match=models.MatchValue(value=user_role)
            )
        ]
    )
    
    results = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        query_filter=search_filter,
        limit=limit
    )
    
    retrieved = []
    for hit in results:
        # Lowered semantic threshold to allow generic queries to return best available documents
        if hit.score >= 0.0:
            retrieved.append({
                "content": hit.payload.get("content"),
                "allowed_role": hit.payload.get("allowed_role"),
                "category": hit.payload.get("category"),
                "score": float(hit.score)
            })
        
    return retrieved
