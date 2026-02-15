"""
Notes API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List
from uuid import UUID

from app.database import get_db
from app.models import Note
from app.schemas import NoteCreate, NoteUpdate, NoteResponse, NoteListResponse, NoteWithConnections
from app.services.embeddings import generate_embedding
from app.services.connections import update_note_connections, get_note_connections

router = APIRouter()


@router.post("/", response_model=NoteResponse, status_code=201)
async def create_note(
    note: NoteCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new note
    
    - Generates embedding in background
    - Finds and creates connections automatically
    """
    
    # Create note
    db_note = Note(
        title=note.title,
        content=note.content,
        metadata=note.metadata or {}
    )
    
    db.add(db_note)
    await db.commit()
    await db.refresh(db_note)
    
    # Generate embedding and find connections in background
    async def process_note_async():
        # Generate embedding
        embedding = await generate_embedding(note.content)
        
        # Update note with embedding
        db_note.embedding = embedding
        await db.commit()
        
        # Find and create connections
        await update_note_connections(db, db_note.id, embedding)
    
    background_tasks.add_task(process_note_async)
    
    return db_note


@router.get("/", response_model=List[NoteListResponse])
async def list_notes(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    List all notes with preview
    """
    
    result = await db.execute(
        select(Note)
        .order_by(Note.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    notes = result.scalars().all()
    
    # Add preview and connection count
    notes_list = []
    for note in notes:
        # Count connections
        conn_count = await db.scalar(
            select(func.count())
            .select_from(Note)
            .join(NoteConnection, NoteConnection.from_note_id == note.id)
        ) or 0
        
        notes_list.append({
            "id": note.id,
            "title": note.title,
            "preview": note.content[:150] + "..." if len(note.content) > 150 else note.content,
            "metadata": note.metadata or {},
            "created_at": note.created_at,
            "connections": conn_count
        })
    
    return notes_list


@router.get("/{note_id}", response_model=NoteWithConnections)
async def get_note(
    note_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific note with its connections
    """
    
    result = await db.execute(select(Note).where(Note.id == note_id))
    note = result.scalar_one_or_none()
    
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Get connections
    connections = await get_note_connections(db, note_id)
    
    return {
        "note": note,
        "connections": connections
    }


@router.put("/{note_id}", response_model=NoteResponse)
async def update_note(
    note_id: UUID,
    note_update: NoteUpdate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Update a note
    
    - Regenerates embedding if content changed
    - Updates connections automatically
    """
    
    result = await db.execute(select(Note).where(Note.id == note_id))
    db_note = result.scalar_one_or_none()
    
    if not db_note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Update fields
    if note_update.title is not None:
        db_note.title = note_update.title
    
    content_changed = False
    if note_update.content is not None:
        db_note.content = note_update.content
        content_changed = True
    
    if note_update.metadata is not None:
        db_note.metadata = note_update.metadata
    
    await db.commit()
    await db.refresh(db_note)
    
    # If content changed, regenerate embedding and update connections
    if content_changed:
        async def process_update_async():
            embedding = await generate_embedding(db_note.content)
            db_note.embedding = embedding
            await db.commit()
            await update_note_connections(db, db_note.id, embedding)
        
        background_tasks.add_task(process_update_async)
    
    return db_note


@router.delete("/{note_id}", status_code=204)
async def delete_note(
    note_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a note
    
    - Connections are automatically deleted (CASCADE)
    """
    
    result = await db.execute(select(Note).where(Note.id == note_id))
    note = result.scalar_one_or_none()
    
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    await db.delete(note)
    await db.commit()
    
    return None
