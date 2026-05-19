from backend.database import SessionLocal
from backend.main import run_background_reindexing

if __name__ == "__main__":
    print("Starting background reindexing...")
    run_background_reindexing(lambda: SessionLocal())
    print("Done reindexing.")
