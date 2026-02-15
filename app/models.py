"""
Database models for Nous
"""

from sqlalchemy import Column, String, Text, DateTime, Float, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import uuid

from app.database import Base


class Note(Base):
    __tablename__ = "notes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    
    # Vector embedding for semantic search
    embedding = Column(Vector(1536), nullable=True)
    
    # Metadata stored as JSON
    note_metadata = Column(JSONB, nullable=True, default={})
    # Example note_metadata: {"tags": ["python", "fastapi"], "source_url": "...", ...}
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Index for vector similarity search
    __table_args__ = (
        Index(
            'ix_notes_embedding',
            embedding,
            postgresql_using='ivfflat',
            postgresql_with={'lists': 100},
            postgresql_ops={'embedding': 'vector_cosine_ops'}
        ),
    )


class NoteConnection(Base):
    __tablename__ = "note_connections"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    from_note_id = Column(UUID(as_uuid=True), ForeignKey('notes.id', ondelete='CASCADE'), nullable=False)
    to_note_id = Column(UUID(as_uuid=True), ForeignKey('notes.id', ondelete='CASCADE'), nullable=False)
    
    # Type of connection
    connection_type = Column(String(50), default='similar')
    # Types: 'similar' (AI-found), 'referenced' (user linked), 'tag' (same tag)
    
    # Similarity strength (0-1)
    strength = Column(Float, nullable=False, default=0.0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Indexes
    __table_args__ = (
        Index('ix_note_connections_from', from_note_id),
        Index('ix_note_connections_to', to_note_id),
    )
