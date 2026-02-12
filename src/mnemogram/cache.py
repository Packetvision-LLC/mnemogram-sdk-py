"""Simple LRU cache implementation for caching API responses"""

import time
from typing import Optional, Any, Dict, Tuple
from collections import OrderedDict
import threading


class CacheEntry:
    """Cache entry with TTL support"""
    
    def __init__(self, data: Any, ttl: int):
        self.data = data
        self.timestamp = time.time()
        self.ttl = ttl
    
    def is_expired(self) -> bool:
        """Check if the cache entry is expired"""
        return time.time() - self.timestamp > self.ttl


class TTLCache:
    """Thread-safe TTL cache with LRU eviction"""
    
    def __init__(self, max_entries: int = 100, default_ttl: int = 300):
        """
        Initialize the cache
        
        Args:
            max_entries: Maximum number of entries to store
            default_ttl: Default TTL in seconds (300 = 5 minutes)
        """
        self.max_entries = max_entries
        self.default_ttl = default_ttl
        self._cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self._lock = threading.RLock()
    
    def _cleanup_expired(self) -> None:
        """Remove expired entries"""
        current_time = time.time()
        expired_keys = []
        
        for key, entry in self._cache.items():
            if entry.is_expired():
                expired_keys.append(key)
        
        for key in expired_keys:
            self._cache.pop(key, None)
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get a value from the cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        with self._lock:
            entry = self._cache.get(key)
            if entry is None or entry.is_expired():
                if entry is not None:
                    self._cache.pop(key, None)
                return None
            
            # Move to end (most recently used)
            self._cache.move_to_end(key)
            return entry.data
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """
        Set a value in the cache
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: TTL in seconds (uses default_ttl if None)
        """
        with self._lock:
            # Clean up expired entries first
            self._cleanup_expired()
            
            # Remove existing entry if present
            if key in self._cache:
                self._cache.pop(key)
            
            # Create new entry
            entry = CacheEntry(value, ttl or self.default_ttl)
            self._cache[key] = entry
            
            # Evict oldest if over limit
            while len(self._cache) > self.max_entries:
                self._cache.popitem(last=False)  # Remove oldest (first in OrderedDict)
    
    def clear(self) -> None:
        """Clear all entries from the cache"""
        with self._lock:
            self._cache.clear()
    
    def size(self) -> int:
        """Get the current cache size"""
        with self._lock:
            self._cleanup_expired()
            return len(self._cache)
    
    def stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self._lock:
            self._cleanup_expired()
            return {
                'size': len(self._cache),
                'max_entries': self.max_entries,
                'default_ttl': self.default_ttl
            }