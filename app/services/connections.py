"""
Connections service - finds and creates connections between notes
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from typing import List, Dict
from uuid import UUID

from app.models import Note, NoteConnection
from app.config import settings


async def find_similar_notes(
    db: AsyncSession,
    note_id: UUID,
    embedding: List[float],
    limit: int = None
) -> List[Dict]:
    """
    Find notes similar to the given embedding
    
    Args:
        db: Database session
        note_id: ID of the note to find similarities for
        embedding: Vector embedding of the note
        limit: Max number of similar notes to return
    
    Returns:
        List of dicts with note info and similarity score
    """
    
    if limit is None:
        limit = settings.MAX_CONNECTIONS_PER_NOTE
    
    # SQL query using pgvector similarity search
    # <=> is cosine distance operator
    # 1 - distance = similarity (0-1)
    query = text("""
        SELECT 
            id,
            title,
            1 - (embedding <=> :embedding) AS similarity
        FROM notes
        WHERE id != :note_id
            AND embedding IS NOT NULL
            AND 1 - (embedding <=> :embedding) > :threshold
        ORDER BY embedding <=> :embedding
        LIMIT :limit
    """)
    
    result = await db.execute(
    query,
    {
        "embedding": "[" + ",".join(map(str, embedding)) + "]",
        "note_id": str(note_id),
        "threshold": settings.SIMILARITY_THRESHOLD,
        "limit": limit
    }
)   
    
    return [
        {
            "id": row.id,
            "title": row.title,
            "similarity": float(row.similarity)
        }
        for row in result
    ]


async def create_connections(
    db: AsyncSession,
    from_note_id: UUID,
    similar_notes: List[Dict]
) -> List[NoteConnection]:
    """
    Create connection records between notes
    
    Args:
        db: Database session
        from_note_id: Source note ID
        similar_notes: List of similar notes with similarity scores
    
    Returns:
        List of created NoteConnection objects
    """
    
    connections = []
    
    for similar_note in similar_notes:
        # Check if connection already exists
        existing = await db.execute(
            select(NoteConnection).where(
                NoteConnection.from_note_id == from_note_id,
                NoteConnection.to_note_id == similar_note["id"]
            )
        )
        
        if existing.scalar_one_or_none():
            continue  # Skip if already exists
        
        # Create new connection
        connection = NoteConnection(
            from_note_id=from_note_id,
            to_note_id=similar_note["id"],
            connection_type="similar",
            strength=similar_note["similarity"]
        )
        
        db.add(connection)
        connections.append(connection)
    
    await db.commit()
    return connections


async def update_note_connections(
    db: AsyncSession,
    note_id: UUID,
    embedding: List[float]
):
    """
    Update all connections for a note after content changes
    
    This is called when:
    - A new note is created
    - A note's content is updated
    
    It will:
    1. Find similar notes
    2. Create/update connections
    """
    
    # Find similar notes
    similar_notes = await find_similar_notes(db, note_id, embedding)
    
    # Delete old connections for this note
    await db.execute(
        text("DELETE FROM note_connections WHERE from_note_id = :note_id"),
        {"note_id": str(note_id)}
    )
    
    # Create new connections
    if similar_notes:
        await create_connections(db, note_id, similar_notes)


async def get_note_connections(
    db: AsyncSession,
    note_id: UUID
) -> List[Dict]:
    """
    Get all connections for a specific note with connected note details
    
    Returns:
        List of connected notes with their info
    """
    
    query = text("""
        SELECT 
            n.id,
            n.title,
            n.created_at,
            n.note_metadata,
            nc.connection_type,
            nc.strength
        FROM note_connections nc
        JOIN notes n ON nc.to_note_id = n.id
        WHERE nc.from_note_id = :note_id
        ORDER BY nc.strength DESC
    """)
    
    result = await db.execute(query, {"note_id": str(note_id)})
    
    return [
        {
            "id": str(row.id),
            "title": row.title,
            "created_at": row.created_at,
            "tags": row.metadata.get("tags", []) if row.metadata else [],
            "connection_type": row.connection_type,
            "strength": float(row.strength)
        }
        for row in result
    ]
