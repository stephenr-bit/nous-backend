"""
Graph API endpoints - knowledge graph visualization data
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.database import get_db
from app.schemas import GraphResponse, GraphNode, GraphEdge

router = APIRouter()


@router.get("/", response_model=GraphResponse)
async def get_knowledge_graph(
    db: AsyncSession = Depends(get_db)
):
    """
    Get complete knowledge graph
    
    Returns:
        - nodes: All notes
        - edges: All connections between notes
    
    Use this to render the interactive graph visualization
    """
    
    # Get all notes as nodes
    nodes_query = text("""
        SELECT 
            n.id,
            n.title,
            n.metadata,
            COUNT(nc.id) as connection_count
        FROM notes n
        LEFT JOIN note_connections nc ON n.id = nc.from_note_id
        GROUP BY n.id, n.title, n.metadata
    """)
    
    nodes_result = await db.execute(nodes_query)
    
    nodes = [
        GraphNode(
            id=str(row.id),
            title=row.title,
            tags=row.metadata.get("tags", []) if row.metadata else [],
            connections=row.connection_count
        )
        for row in nodes_result
    ]
    
    # Get all connections as edges
    edges_query = text("""
        SELECT 
            from_note_id as source,
            to_note_id as target,
            strength
        FROM note_connections
        WHERE strength > 0.5
        ORDER BY strength DESC
    """)
    
    edges_result = await db.execute(edges_query)
    
    edges = [
        GraphEdge(
            source=str(row.source),
            target=str(row.target),
            strength=float(row.strength)
        )
        for row in edges_result
    ]
    
    return GraphResponse(
        nodes=nodes,
        edges=edges
    )


@router.get("/node/{note_id}", response_model=GraphResponse)
async def get_node_subgraph(
    note_id: str,
    depth: int = 1,
    db: AsyncSession = Depends(get_db)
):
    """
    Get subgraph centered on a specific note
    
    Args:
        note_id: Center note
        depth: How many hops away to include (1 or 2)
    
    Useful for "show me notes related to this one"
    """
    
    # Get connected notes up to specified depth
    if depth == 1:
        # Direct connections only
        query = text("""
            WITH connected_notes AS (
                SELECT to_note_id as id FROM note_connections WHERE from_note_id = :note_id
                UNION
                SELECT :note_id as id
            )
            SELECT 
                n.id,
                n.title,
                n.metadata,
                COUNT(nc.id) as connection_count
            FROM notes n
            LEFT JOIN note_connections nc ON n.id = nc.from_note_id
            WHERE n.id IN (SELECT id FROM connected_notes)
            GROUP BY n.id, n.title, n.metadata
        """)
    else:
        # Two hops away
        query = text("""
            WITH RECURSIVE connected_notes AS (
                -- Start with the note itself
                SELECT :note_id as id, 0 as depth
                UNION
                -- Add directly connected notes
                SELECT nc.to_note_id as id, 1 as depth
                FROM note_connections nc
                WHERE nc.from_note_id = :note_id
                UNION
                -- Add notes connected to those notes
                SELECT nc2.to_note_id as id, 2 as depth
                FROM note_connections nc1
                JOIN note_connections nc2 ON nc1.to_note_id = nc2.from_note_id
                WHERE nc1.from_note_id = :note_id
            )
            SELECT 
                n.id,
                n.title,
                n.metadata,
                COUNT(nc.id) as connection_count
            FROM notes n
            LEFT JOIN note_connections nc ON n.id = nc.from_note_id
            WHERE n.id IN (SELECT DISTINCT id FROM connected_notes)
            GROUP BY n.id, n.title, n.metadata
        """)
    
    nodes_result = await db.execute(query, {"note_id": note_id})
    
    nodes = [
        GraphNode(
            id=str(row.id),
            title=row.title,
            tags=row.metadata.get("tags", []) if row.metadata else [],
            connections=row.connection_count
        )
        for row in nodes_result
    ]
    
    # Get edges between these nodes
    node_ids = [node.id for node in nodes]
    edges_query = text("""
        SELECT 
            from_note_id as source,
            to_note_id as target,
            strength
        FROM note_connections
        WHERE from_note_id = ANY(:node_ids)
            AND to_note_id = ANY(:node_ids)
        ORDER BY strength DESC
    """)
    
    edges_result = await db.execute(edges_query, {"node_ids": node_ids})
    
    edges = [
        GraphEdge(
            source=str(row.source),
            target=str(row.target),
            strength=float(row.strength)
        )
        for row in edges_result
    ]
    
    return GraphResponse(
        nodes=nodes,
        edges=edges
    )
