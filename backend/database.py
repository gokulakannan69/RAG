import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Database URL configuration (PostgreSQL production fallback, SQLite local development)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./enterprise_rag.db")

# Use SQLite settings if needed
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 1. User Model
class DBUser(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="Intern")
    created_at = Column(DateTime, default=datetime.utcnow)

# 2. Document Metadata Model
class DBDocument(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False) # PDF, DOCX, TXT, CSV
    size_bytes = Column(Integer, nullable=False)
    allowed_role = Column(String, nullable=False)
    category = Column(String, nullable=False) # Finance, HR, Security, etc.
    uploaded_by = Column(String, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    snippet = Column(Text, nullable=True)

# 3. Security Audit Log Model
class DBAuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    username = Column(String, nullable=False)
    role = Column(String, nullable=False)
    action = Column(String, nullable=False) # QUERY, UPLOAD, LOGIN, REINDEX
    query_text = Column(Text, nullable=True)
    access_status = Column(String, nullable=False) # GRANTED, DENIED, ISOLATION_BLOCKED
    latency_ms = Column(Integer, nullable=True)

# Create tables
def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
