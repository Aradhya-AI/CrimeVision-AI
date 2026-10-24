import os
import sys
import hashlib
from pathlib import Path

# Add backend to sys.path
backend_path = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.models.schemas import CaseModel, EvidenceModel

def sync_demo_db():
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()

    case = db.query(CaseModel).filter_by(id="CASE-DEMO-706301").first()
    if not case:
        print("Demo case not found in DB.")
        return

    uploads_case_dir = Path(settings.UPLOADS_DIR) / case.id
    uploads_case_dir.mkdir(parents=True, exist_ok=True)

    ev_list = db.query(EvidenceModel).filter_by(case_id=case.id).all()
    for ev in ev_list:
        target_path = uploads_case_dir / ev.filename
        if target_path.exists():
            ev.file_path = str(target_path)
            ev.file_size_bytes = target_path.stat().st_size
            sha = hashlib.sha256()
            with open(target_path, "rb") as f:
                for chunk in iter(lambda: f.read(65536), b""):
                    sha.update(chunk)
            ev.sha256_hash = sha.hexdigest()
            print(f"Updated {ev.filename}: {ev.file_path} (size={ev.file_size_bytes}, hash={ev.sha256_hash[:8]}...)")

    db.commit()
    db.close()
    print("Database sync completed successfully.")

if __name__ == "__main__":
    sync_demo_db()
