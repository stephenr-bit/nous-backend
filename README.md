# Nous Backend

FastAPI backend for Nous - Your Extended Mind knowledge management system.

## Features

- ✅ **CRUD API** for notes
- ✅ **Vector embeddings** using OpenAI
- ✅ **Semantic search** with pgvector
- ✅ **Auto-connections** between similar notes
- ✅ **Knowledge graph** API
- ✅ **Stats dashboard** API

## Tech Stack

- **FastAPI** - Modern Python web framework
- **PostgreSQL + pgvector** - Database with vector similarity search
- **SQLAlchemy** - Async ORM
- **OpenAI API** - Text embeddings

## Setup

### 1. Prerequisites

- Python 3.10+
- PostgreSQL 14+ with pgvector extension
- OpenAI API key

### 2. Install PostgreSQL and pgvector

**macOS (Homebrew):**
```bash
brew install postgresql@14
brew services start postgresql@14

# Install pgvector
git clone --branch v0.5.1 https://github.com/pgvector/pgvector.git
cd pgvector
make
make install
```

**Ubuntu/Debian:**
```bash
sudo apt install postgresql-14 postgresql-server-dev-14
sudo systemctl start postgresql

# Install pgvector
git clone --branch v0.5.1 https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install
```

### 3. Create Database

```bash
# Connect to PostgreSQL
psql postgres

# Create database and user
CREATE DATABASE nous;
CREATE USER nous_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE nous TO nous_user;

# Enable pgvector extension
\c nous
CREATE EXTENSION vector;

# Exit
\q
```

### 4. Install Python Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 5. Environment Variables

```bash
# Copy example
cp .env.example .env

# Edit .env with your values
# - DATABASE_URL: Your PostgreSQL connection string
# - OPENAI_API_KEY: Your OpenAI API key
```

### 6. Run Server

```bash
# Development
python main.py

# Or with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Server runs on: `http://localhost:8000`

API docs available at: `http://localhost:8000/docs`

## API Endpoints

### Notes
- `POST /api/notes` - Create note
- `GET /api/notes` - List all notes
- `GET /api/notes/{id}` - Get note with connections
- `PUT /api/notes/{id}` - Update note
- `DELETE /api/notes/{id}` - Delete note

### Search
- `POST /api/search` - Semantic search
- `GET /api/search/tags/{tag}` - Search by tag

### Graph
- `GET /api/graph` - Get full knowledge graph
- `GET /api/graph/node/{id}` - Get node subgraph

### Stats
- `GET /api/stats` - Get dashboard statistics

## Project Structure

```
nous-backend/
├── main.py                 # FastAPI app entry point
├── app/
│   ├── config.py          # Configuration
│   ├── database.py        # Database setup
│   ├── models.py          # SQLAlchemy models
│   ├── schemas.py         # Pydantic schemas
│   ├── api/               # API endpoints
│   │   ├── notes.py
│   │   ├── search.py
│   │   ├── graph.py
│   │   └── stats.py
│   └── services/          # Business logic
│       ├── embeddings.py  # OpenAI integration
│       └── connections.py # Connection finding
├── requirements.txt
├── .env.example
└── README.md
```

## How It Works

### 1. Creating a Note

```python
POST /api/notes
{
    "title": "API Gateway Patterns",
    "content": "API Gateways provide...",
    "metadata": {"tags": ["architecture", "microservices"]}
}
```

**What happens:**
1. Note is saved to database
2. Background task generates embedding using OpenAI
3. System finds similar notes using vector search
4. Connections are automatically created

### 2. Semantic Search

```python
POST /api/search
{
    "query": "microservice architecture",
    "limit": 10
}
```

**What happens:**
1. Query is converted to embedding
2. Database finds notes with similar embeddings
3. Returns ranked results by similarity

### 3. Knowledge Graph

```python
GET /api/graph
```

Returns all notes (nodes) and connections (edges) for visualization.

## Deployment

### Railway (Recommended)

1. Push code to GitHub
2. Create Railway project
3. Add PostgreSQL service
4. Add web service (connects to your repo)
5. Set environment variables:
   - `OPENAI_API_KEY`
   - Railway auto-sets `DATABASE_URL`
6. Deploy!

### Manual Deployment

```bash
# Set production environment variables
export DEBUG=False
export DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db

# Run with Gunicorn
pip install gunicorn
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Development

### Run Tests
```bash
pytest
```

### Interactive API Docs
Visit `http://localhost:8000/docs` for Swagger UI

### Database Migrations (Optional)
```bash
# Initialize Alembic
alembic init migrations

# Create migration
alembic revision --autogenerate -m "description"

# Apply migration
alembic upgrade head
```

## Troubleshooting

**pgvector not found:**
```bash
# Make sure extension is installed
psql -d nous -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

**OpenAI API errors:**
- Check your API key in `.env`
- Ensure you have credits in your OpenAI account

**Database connection errors:**
- Verify PostgreSQL is running
- Check DATABASE_URL format
- Ensure database `nous` exists

## Next Steps

- [ ] Add authentication (JWT tokens)
- [ ] Implement caching (Redis)
- [ ] Add rate limiting
- [ ] Set up background job queue (Celery)
- [ ] Add file upload support (S3)
- [ ] Implement full-text search (PostgreSQL FTS)

## License

MIT
