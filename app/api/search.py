"""
Search API endpoints - semantic search using embeddings
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.database import get_db
from app.schemas import SearchRequest, SearchResponse, SearchResult, NoteResponse
from app.services.embeddings import generate_embedding

router = APIRouter()


@router.post("/", response_model=SearchResponse)
async def search_notes(
    search: SearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Semantic search across all notes
    
    Uses vector similarity to find notes related to the query,
    even if they don't contain the exact words
    
    Example:
        Query: "microservices architecture"
        Finds: notes about API Gateway, Load Balancing, Service Mesh, etc.
    """
    
    # Generate embedding for search query
    query_embedding = await generate_embedding(search.query)
    
    # Search using vector similarity
    query_sql = text("""
        SELECT 
            id,
            title,
            content,
            metadata,
            created_at,
            updated_at,
            1 - (embedding <=> :embedding) AS similarity
        FROM notes
        WHERE embedding IS NOT NULL
            AND 1 - (embedding <=> :embedding) > :threshold
        ORDER BY embedding <=> :embedding
        LIMIT :limit
    """)
    
    result = await db.execute(
        query_sql,
        {
            "embedding": query_embedding,
            "threshold": search.similarity_threshold,
            "limit": search.limit
        }
    )
    
    # Format results
    results = []
    for row in result:
        note = NoteResponse(
            id=row.id,
            title=row.title,
            content=row.content,
            metadata=row.metadata or {},
            created_at=row.created_at,
            updated_at=row.updated_at
        )
        
        results.append(SearchResult(
            note=note,
            similarity=float(row.similarity)
        ))
    
    return SearchResponse(
        results=results,
        query=search.query,
        total=len(results)
    )


@router.get("/tags/{tag}", response_model=list[NoteResponse])
async def search_by_tag(
    tag: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Search notes by tag
    
    Example: GET /search/tags/python
    """
    
    query = text("""
        SELECT id, title, content, metadata, created_at, updated_at
        FROM notes
        WHERE metadata->>'tags' LIKE :tag
        ORDER BY created_at DESC
    """)
    
    result = await db.execute(query, {"tag": f'%{tag}%'})
    
    return [
        NoteResponse(
            id=row.id,
            title=row.title,
            content=row.content,
            metadata=row.metadata or {},
            created_at=row.created_at,
            updated_at=row.updated_at
        )
        for row in result
    ]
