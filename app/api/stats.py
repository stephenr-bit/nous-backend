"""
Stats API endpoints - dashboard statistics
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, func, select

from app.database import get_db
from app.schemas import StatsResponse
from app.models import Note, NoteConnection

router = APIRouter()


@router.get("/", response_model=StatsResponse)
async def get_stats(
    db: AsyncSession = Depends(get_db)
):
    """
    Get dashboard statistics
    
    Returns:
        - total_notes: Number of notes
        - total_connections: Number of connections
        - total_topics: Number of unique tags
        - graph_density: Percentage of possible connections that exist
        - recent_activity: Recent notes and updates
    """
    
    # Total notes
    total_notes = await db.scalar(select(func.count()).select_from(Note)) or 0
    
    # Total connections
    total_connections = await db.scalar(
        select(func.count()).select_from(NoteConnection)
    ) or 0
    
    # Unique tags
    tags_query = text("""
        SELECT DISTINCT jsonb_array_elements_text(metadata->'tags') as tag
        FROM notes
        WHERE metadata->'tags' IS NOT NULL
    """)
    tags_result = await db.execute(tags_query)
    total_topics = len(list(tags_result))
    
    # Graph density
    # Density = actual connections / possible connections
    # Possible connections = n * (n-1) where n = number of notes
    if total_notes > 1:
        possible_connections = total_notes * (total_notes - 1)
        graph_density = round((total_connections / possible_connections) * 100, 1)
    else:
        graph_density = 0.0
    
    # Recent activity (last 10 notes)
    recent_query = text("""
        SELECT id, title, created_at, metadata
        FROM notes
        ORDER BY created_at DESC
        LIMIT 10
    """)
    recent_result = await db.execute(recent_query)
    
    recent_activity = [
        {
            "id": str(row.id),
            "title": row.title,
            "created_at": row.created_at.isoformat(),
            "tags": row.metadata.get("tags", []) if row.metadata else []
        }
        for row in recent_result
    ]
    
    return StatsResponse(
        total_notes=total_notes,
        total_connections=total_connections,
        total_topics=total_topics,
        graph_density=graph_density,
        recent_activity=recent_activity
    )
