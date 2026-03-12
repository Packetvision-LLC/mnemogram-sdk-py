"""Type definitions for Mnemogram SDK"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class Memory:
    """Represents a memory in Mnemogram"""

    id: str
    name: str
    description: str
    created_at: datetime
    updated_at: datetime
    size: int
    status: str
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class SearchResult:
    """Represents a search result"""

    id: str
    content: str
    score: float
    metadata: Dict[str, Any]
    memory_id: str


@dataclass
class Usage:
    """Represents API usage statistics"""

    total_requests: int
    total_memories: int
    total_storage_bytes: int
    current_period_requests: int
    current_period_start: datetime
    current_period_end: datetime


@dataclass
class APIKey:
    """Represents an API key"""

    id: str
    name: str
    key: str
    created_at: datetime
    last_used: Optional[datetime] = None
    is_active: bool = True


@dataclass
class IngestRequest:
    """Request payload for ingesting a memory"""

    name: str
    description: str
    file_path: str
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class SearchRequest:
    """Request payload for searching within a memory"""

    memory_id: str
    query: str
    limit: Optional[int] = 10
    threshold: Optional[float] = None


@dataclass
class RecallRequest:
    """Request payload for searching across all memories"""

    query: str
    limit: Optional[int] = 10
    threshold: Optional[float] = None
    memory_ids: Optional[List[str]] = None
