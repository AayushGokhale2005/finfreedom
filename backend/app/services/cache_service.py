"""
Simple in-memory cache service to reduce API calls
For production, replace with Redis
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import threading
import time

class RateLimiter:
    """Global rate limiter to prevent hammering Yahoo Finance"""
    def __init__(self, min_interval_seconds: float = 0.5):
        self.min_interval = min_interval_seconds
        self.last_call_time = 0
        self._lock = threading.Lock()
    
    def wait_if_needed(self):
        """Wait if necessary to maintain minimum interval between calls"""
        with self._lock:
            now = time.time()
            elapsed = now - self.last_call_time
            if elapsed < self.min_interval:
                sleep_time = self.min_interval - elapsed
                time.sleep(sleep_time)
            self.last_call_time = time.time()

class CacheService:
    """Thread-safe in-memory cache with TTL support"""
    
    def __init__(self):
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired"""
        with self._lock:
            if key in self._cache:
                entry = self._cache[key]
                if datetime.now() < entry['expires_at']:
                    return entry['value']
                else:
                    # Expired, remove it
                    del self._cache[key]
            return None
    
    def set(self, key: str, value: Any, ttl_seconds: int = 300):
        """
        Set value in cache with TTL (time to live)
        Default: 5 minutes (300 seconds)
        """
        with self._lock:
            self._cache[key] = {
                'value': value,
                'expires_at': datetime.now() + timedelta(seconds=ttl_seconds)
            }
    
    def delete(self, key: str):
        """Delete a key from cache"""
        with self._lock:
            if key in self._cache:
                del self._cache[key]
    
    def clear(self):
        """Clear all cache"""
        with self._lock:
            self._cache.clear()
    
    def get_stats(self) -> Dict[str, int]:
        """Get cache statistics"""
        with self._lock:
            total = len(self._cache)
            expired = sum(1 for entry in self._cache.values() 
                         if datetime.now() >= entry['expires_at'])
            return {
                'total_entries': total,
                'expired_entries': expired,
                'active_entries': total - expired
            }

# Global cache instance
# Global cache and rate limiter instances
cache = CacheService()
rate_limiter = RateLimiter(min_interval_seconds=0.6)  # Wait 600ms between Yahoo API calls
