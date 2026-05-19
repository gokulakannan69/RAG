import os
import sys

# Ensure backend folder is in path for imports
sys.path.append(os.path.abspath("."))

from backend.database import SessionLocal, init_db, DBDocument
from backend.qdrant_service import setup_qdrant_collection, add_document_chunks_to_qdrant
from backend.generate_docs import generate_enterprise_documents
from backend.auth import ROLES

def run_indexing_pipeline():
    print("[PIPELINE] Initializing Database structures...")
    init_db()
    
    print("[PIPELINE] Generating 100 high-fidelity enterprise documents...")
    generate_enterprise_documents()
    
    print("[PIPELINE] Purging and setting up secure Qdrant collection: corporate_kb...")
    setup_qdrant_collection()
    
    doc_dir = "documents"
    files = [f for f in os.listdir(doc_dir) if f.endswith(".txt")]
    
    db = SessionLocal()
    # Clear existing documents database logs
    db.query(DBDocument).delete()
    db.commit()
    
    print(f"[PIPELINE] Found {len(files)} generated documents. Indexing started...")
    
    for idx, fname in enumerate(files):
        filepath = os.path.join(doc_dir, fname)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            
        # Parse allowed role out of filename
        role_part = fname.replace("doc_", "").split("_")[0]
        # Match against our strict roles
        role_name = "Intern"
        for r in ROLES:
            if r.lower().replace(" ", "_") == role_part:
                role_name = r
                break
                
        # 1. Index inside SQLite / Postgres DB
        db_doc = DBDocument(
            id=idx+1,
            filename=fname,
            file_type="TXT",
            size_bytes=os.path.getsize(filepath),
            allowed_role=role_name,
            category=f"{role_name} Core Operations",
            uploaded_by="system_pipeline",
            snippet=content[:500]
        )
        db.add(db_doc)
        db.commit()
        
        # 2. Embed and upload vector to Qdrant with restricted metadata filter
        add_document_chunks_to_qdrant([content], role_name, f"{role_name} Core Operations")
        
        if (idx+1) % 10 == 0:
            print(f"[PIPELINE] Indexed {idx+1}/100 documents...")
            
    db.close()
    print("[PIPELINE] Indexing complete! Database and Qdrant collections fully synchronized.")

if __name__ == "__main__":
    run_indexing_pipeline()
