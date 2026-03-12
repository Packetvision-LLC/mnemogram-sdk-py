"""Mnemogram API Client"""

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, cast

import httpx

from .cache import TTLCache
from .exceptions import (
    APIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)
from .types import APIKey, Memory, SearchResult, Usage


class MnemogramClient:
    """Mnemogram API Client"""

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        cache: bool = False,
        cache_ttl: int = 300,
        cache_max_entries: int = 100,
    ):
        """
        Initialize the Mnemogram client

        Args:
            api_key: Your Mnemogram API key
            base_url: Base URL for the API (defaults to production)
            cache: Enable client-side caching (default: False)
            cache_ttl: Cache TTL in seconds (default: 300 = 5 minutes)
            cache_max_entries: Maximum cache entries (default: 100)
        """
        if not api_key:
            raise ValidationError("API key is required")

        self.api_key = api_key
        self.base_url = base_url or "https://api.mnemogram.com"

        # Remove trailing slash
        self.base_url = self.base_url.rstrip("/")

        self.client = httpx.Client(
            headers={
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "mnemogram-python-sdk/0.1.0",
            },
            timeout=30.0,
        )

        # Initialize cache if enabled
        self._cache = TTLCache(cache_max_entries, cache_ttl) if cache else None

    def __enter__(self) -> "MnemogramClient":
        return self

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        self.client.close()

    def close(self) -> None:
        """Close the HTTP client"""
        self.client.close()

    def _get_cache_key(
        self, method: str, endpoint: str, json_data: Optional[Dict] = None
    ) -> str:
        """Generate a cache key for the request"""
        key_parts = [method, endpoint]
        if json_data:
            # Create deterministic hash of the JSON data
            json_str = json.dumps(json_data, sort_keys=True)
            key_parts.append(hashlib.md5(json_str.encode()).hexdigest())
        return ":".join(key_parts)

    def _should_cache(self, method: str, endpoint: str) -> bool:
        """Determine if this request should be cached"""
        if not self._cache:
            return False

        # Only cache GET requests and POST requests for search/recall operations
        if method == "GET":
            return True

        if method == "POST" and ("/search" in endpoint or "/recall" in endpoint):
            return True

        return False

    def _make_request(
        self,
        method: str,
        endpoint: str,
        json_data: Optional[Dict] = None,
        files: Optional[Dict] = None,
        params: Optional[Dict] = None,
        skip_cache: bool = False,
    ) -> Dict[str, Any]:
        """Make an HTTP request to the API"""
        # Check cache first
        cache_key = None
        if not skip_cache and self._should_cache(method, endpoint) and self._cache:
            cache_key = self._get_cache_key(method, endpoint, json_data)
            cached_result = self._cache.get(cache_key)
            if cached_result is not None:
                return cast(Dict[str, Any], cached_result)

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            response = self.client.request(
                method=method, url=url, json=json_data, files=files, params=params
            )
        except httpx.RequestError as exc:
            raise APIError(f"Request failed: {exc}") from exc

        # Handle different status codes
        if response.status_code == 401:
            raise AuthenticationError("Invalid API key")
        elif response.status_code == 404:
            raise NotFoundError("Resource not found")
        elif response.status_code == 429:
            raise RateLimitError("Rate limit exceeded")
        elif response.status_code >= 400:
            try:
                error_data = response.json()
                message = error_data.get("error", "API request failed")
            except ValueError:
                message = f"API request failed with status {response.status_code}"
            raise APIError(
                message,
                response.status_code,
                error_data if "error_data" in locals() else {},
            )

        try:
            result = cast(Dict[str, Any], response.json())
        except ValueError:
            result = {}

        # Cache successful responses for search/recall operations
        if not skip_cache and cache_key and self._cache:
            self._cache.set(cache_key, result)

        return result

    def ingest(self, name: str, description: str, file_path: str) -> Memory:
        """
        Upload a memory to Mnemogram

        Args:
            name: Name for the memory
            description: Description of the memory
            file_path: Path to the file to upload

        Returns:
            Memory object representing the created memory
        """
        if not Path(file_path).exists():
            raise ValidationError(f"File not found: {file_path}")

        with open(file_path, "rb") as f:
            files = {"file": f}
            data = {"name": name, "description": description}

            response_data = self._make_request(
                "POST", "/memories", files=files, params=data, skip_cache=True
            )

        return Memory(
            id=response_data["id"],
            name=response_data["name"],
            description=response_data["description"],
            created_at=datetime.fromisoformat(
                response_data["created_at"].replace("Z", "+00:00")
            ),
            updated_at=datetime.fromisoformat(
                response_data["updated_at"].replace("Z", "+00:00")
            ),
            size=response_data["size"],
            status=response_data["status"],
            metadata=response_data.get("metadata"),
        )

    def search(self, memory_id: str, query: str) -> List[SearchResult]:
        """
        Search within a specific memory

        Args:
            memory_id: ID of the memory to search
            query: Search query

        Returns:
            List of search results
        """
        data = {"query": query}
        response_data = self._make_request(
            "POST", f"/memories/{memory_id}/search", json_data=data
        )

        results = []
        for result in response_data.get("results", []):
            results.append(
                SearchResult(
                    id=result["id"],
                    content=result["content"],
                    score=result["score"],
                    metadata=result["metadata"],
                    memory_id=memory_id,
                )
            )

        return results

    def recall(self, query: str) -> List[SearchResult]:
        """
        Search across all memories

        Args:
            query: Search query

        Returns:
            List of search results from all memories
        """
        data = {"query": query}
        response_data = self._make_request("POST", "/recall", json_data=data)

        results = []
        for result in response_data.get("results", []):
            results.append(
                SearchResult(
                    id=result["id"],
                    content=result["content"],
                    score=result["score"],
                    metadata=result["metadata"],
                    memory_id=result["memory_id"],
                )
            )

        return results

    def list_memories(self) -> List[Memory]:
        """
        List all memories

        Returns:
            List of Memory objects
        """
        response_data = self._make_request("GET", "/memories")

        memories = []
        for memory_data in response_data.get("memories", []):
            memories.append(
                Memory(
                    id=memory_data["id"],
                    name=memory_data["name"],
                    description=memory_data["description"],
                    created_at=datetime.fromisoformat(
                        memory_data["created_at"].replace("Z", "+00:00")
                    ),
                    updated_at=datetime.fromisoformat(
                        memory_data["updated_at"].replace("Z", "+00:00")
                    ),
                    size=memory_data["size"],
                    status=memory_data["status"],
                    metadata=memory_data.get("metadata"),
                )
            )

        return memories

    def delete_memory(self, memory_id: str) -> bool:
        """
        Delete a memory

        Args:
            memory_id: ID of the memory to delete

        Returns:
            True if deletion was successful
        """
        self._make_request("DELETE", f"/memories/{memory_id}", skip_cache=True)
        return True

    def get_usage(self) -> Usage:
        """
        Get usage statistics

        Returns:
            Usage object with statistics
        """
        response_data = self._make_request("GET", "/usage")

        return Usage(
            total_requests=response_data["total_requests"],
            total_memories=response_data["total_memories"],
            total_storage_bytes=response_data["total_storage_bytes"],
            current_period_requests=response_data["current_period_requests"],
            current_period_start=datetime.fromisoformat(
                response_data["current_period_start"].replace("Z", "+00:00")
            ),
            current_period_end=datetime.fromisoformat(
                response_data["current_period_end"].replace("Z", "+00:00")
            ),
        )

    def list_api_keys(self) -> List[APIKey]:
        """
        List all API keys

        Returns:
            List of APIKey objects
        """
        response_data = self._make_request("GET", "/api-keys")

        keys = []
        for key_data in response_data.get("keys", []):
            last_used = None
            if key_data.get("last_used"):
                last_used = datetime.fromisoformat(
                    key_data["last_used"].replace("Z", "+00:00")
                )

            keys.append(
                APIKey(
                    id=key_data["id"],
                    name=key_data["name"],
                    key=key_data.get("key", "***"),
                    created_at=datetime.fromisoformat(
                        key_data["created_at"].replace("Z", "+00:00")
                    ),
                    last_used=last_used,
                    is_active=key_data.get("is_active", True),
                )
            )

        return keys

    def create_api_key(self, name: str) -> APIKey:
        """
        Create a new API key

        Args:
            name: Name for the API key

        Returns:
            APIKey object for the created key
        """
        data = {"name": name}
        response_data = self._make_request(
            "POST", "/api-keys", json_data=data, skip_cache=True
        )

        return APIKey(
            id=response_data["id"],
            name=response_data["name"],
            key=response_data["key"],
            created_at=datetime.fromisoformat(
                response_data["created_at"].replace("Z", "+00:00")
            ),
            last_used=None,
            is_active=True,
        )

    def revoke_api_key(self, key_id: str) -> bool:
        """
        Revoke an API key

        Args:
            key_id: ID of the key to revoke

        Returns:
            True if revocation was successful
        """
        self._make_request("DELETE", f"/api-keys/{key_id}", skip_cache=True)
        return True

    def clear_cache(self) -> None:
        """Clear the client-side cache (if caching is enabled)"""
        if self._cache:
            self._cache.clear()

    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics

        Returns:
            Dictionary with cache statistics
        """
        if self._cache:
            return {**self._cache.stats(), "enabled": True}
        else:
            return {"size": 0, "max_entries": 0, "default_ttl": 0, "enabled": False}
