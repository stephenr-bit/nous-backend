"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID


# ============= Note Schemas =============

class NoteCreate(BaseModel):
    """Schema for creating a new note"""
    title: str = Field(..., min_length=1, max_length=500)
    content: str = Field(..., min_length=1)
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)
    # metadata can include: {"tags": ["python", "ai"], "source_url": "..."}


class NoteUpdate(BaseModel):
    """Schema for updating a note"""
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    content: Optional[str] = Field(None, min_length=1)
    metadata: Optional[Dict[str, Any]] = None

class NoteResponse(BaseModel):
    """Schema for note response"""
    id: UUID
    title: str
    content: str
    metadata: Dict[str, Any] = Field(alias='note_metadata')
    created_at: datetime
    updated_at: Optional[datetime]
    
    # Optional: include connections in response
    connections: Optional[int] = None  # Number of connections
    
    class Config:
        from_attributes = True
        populate_by_name = True
        
    """Schema for note response"""
    id: UUID
    title: str
    content: str
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: Optional[datetime]
    
    # Optional: include connections in response
    connections: Optional[int] = None  # Number of connections
    
    class Config:
        from_attributes = True


class NoteListResponse(BaseModel):
    """Schema for listing notes with preview"""
    id: UUID
    title: str
    preview: str  # First 150 chars of content
    metadata: Dict[str, Any]
    created_at: datetime
    connections: int = 0
    
    class Config:
        from_attributes = True


# ============= Search Schemas =============

class SearchRequest(BaseModel):
    """Schema for search request"""
    query: str = Field(..., min_length=1)
    limit: int = Field(default=10, ge=1, le=50)
    similarity_threshold: float = Field(default=0.7, ge=0.0, le=1.0)


class SearchResult(BaseModel):
    """Schema for search result"""
    note: NoteResponse
    similarity: float = Field(..., ge=0.0, le=1.0)


class SearchResponse(BaseModel):
    """Schema for search response"""
    results: List[SearchResult]
    query: str
    total: int


# ============= Connection Schemas =============

class ConnectionResponse(BaseModel):
    """Schema for note connection"""
    id: UUID
    from_note_id: UUID
    to_note_id: UUID
    connection_type: str
    strength: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class NoteWithConnections(BaseModel):
    """Schema for note with its connections"""
    note: NoteResponse
    connections: List[Dict[str, Any]]  # Connected notes with similarity


# ============= Graph Schemas =============

class GraphNode(BaseModel):
    """Schema for graph node"""
    id: str  # UUID as string for JSON
    title: str
    tags: List[str]
    connections: int


class GraphEdge(BaseModel):
    """Schema for graph edge"""
    source: str  # from_note_id
    target: str  # to_note_id
    strength: float


class GraphResponse(BaseModel):
    """Schema for knowledge graph"""
    nodes: List[GraphNode]
    edges: List[GraphEdge]


# ============= Stats Schemas =============

class StatsResponse(BaseModel):
    """Schema for statistics"""
    total_notes: int
    total_connections: int
    total_topics: int  # Unique tags
    graph_density: float  # Percentage of possible connections
    recent_activity: List[Dict[str, Any]]  # Recent notes/updates
