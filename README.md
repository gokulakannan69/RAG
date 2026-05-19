# SECURE-RAG Enterprise Platform

A complete Enterprise Retrieval-Augmented Generation (RAG) system with strict Role-Based Access Control (RBAC) and high-fidelity corporate semantics.

## Features
- **100 Sample Documents**: Automatically generated across 10 distinct corporate hierarchy levels.
- **Strict RBAC Enforcement**: Document access is restricted using Qdrant payload filters. Users can only query documents associated directly with their authorized clearance level.
- **Semantic Search**: Uses `BAAI/bge-small-en-v1.5` FastEmbed for high-quality, high-speed vector embeddings.
- **Enterprise Architecture**:
  - **Vector Database**: Qdrant (via Docker).
  - **Relational Database**: PostgreSQL (via Docker) for audit logs, users, and document metadata.
  - **Backend**: FastAPI with robust auth and background task indexing.
  - **Frontend**: Next.js 15 React application with a premium UI.

## Project Structure
```text
RAG/
├── backend/            # FastAPI Backend Application
│   ├── main.py         # Primary API endpoints and background tasks
│   ├── auth.py         # JWT authentication and RBAC logic
│   ├── database.py     # SQLAlchemy PostgreSQL models
│   ├── qdrant_service.py # Vector database integration
│   ├── generate_docs.py# Sample data generation script
│   └── requirements.txt# Backend Python dependencies
├── documents/          # 100 Auto-generated role-based local text files
├── frontend/           # Next.js 15 React Application
│   ├── src/app/        # Next.js App Router pages
│   ├── package.json    # Node dependencies
│   └── tailwind.config.js # Styling configuration
├── qdrant_db/          # Persistent local vector database storage
├── docker-compose.yml  # Infrastructure (Postgres etc)
├── reindex_manual.py   # Script to trigger offline vector reindexing
└── README.md           # Project documentation
```

## Setup & Installation

### 1. Start Infrastructure (Databases)
```bash
docker-compose up -d
```

### 2. Start the FastAPI Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 5000
```

### 3. Start the Next.js Frontend
```bash
cd frontend
npm install
npm run dev
```
The application will be accessible at `http://localhost:3000`.

## Example Queries for Testing
- **Intern Query**: "What is the coffee machine code?" (Accessible strictly to Intern)
- **CEO Top Secret**: "What is the authorization code for shield core systems?" (Requires CEO level)

## Test Accounts & Login Credentials

All accounts share the same default password: **`password123`**

| Level | Role | Username |
|-------|------|----------|
| 0 | Intern | `intern_dev` |
| 1 | Junior Developer | `user_junior_developer` |
| 2 | Mid-Level Developer | `user_mid_level_developer` |
| 3 | Senior Developer | `user_senior_developer` |
| 4 | Team Lead | `user_team_lead` |
| 5 | Department Manager | `user_department_manager` |
| 6 | General Manager | `user_general_manager` |
| 7 | Director | `user_director` |
| 8 | VP | `user_vp` |
| 9 | CEO | `ceo_admin` |