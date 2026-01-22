"""
Cache module for Recruiter Pro AI
Handles Redis caching operations using Upstash
"""
import os
import json
import hashlib
from typing import Optional, Any
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

# Try to import Redis client
try:
    from redis import Redis
    from redis.exceptions import RedisError, ConnectionError
    REDIS_AVAILABLE = True
except ImportError:
    logger.warning("Redis package not installed. Caching will be disabled.")
    REDIS_AVAILABLE = False


# ============================================
# Cache Manager
# ============================================

class CacheManager:
    """Manages Redis cache operations."""
    
    def __init__(self):
        self.redis_url = os.getenv("UPSTASH_REDIS_REST_URL")
        self.redis_token = os.getenv("UPSTASH_REDIS_REST_TOKEN")
        self.redis_client = None
        self.enabled = False
        
        # Cache TTL configuration
        self.default_ttl = int(os.getenv("CACHE_TTL_SECONDS", "3600"))  # 1 hour default
        
        if REDIS_AVAILABLE and self.redis_url:
            self._initialize_redis()
        else:
            logger.warning("Redis not configured. Caching disabled.")
    
    def _initialize_redis(self):
        """Initialize Redis client."""
        try:
            # For Upstash REST API
            if self.redis_url and "upstash.io" in self.redis_url:
                # Use upstash-redis package if available
                try:
                    from upstash_redis import Redis as UpstashRedis
                    self.redis_client = UpstashRedis(
                        url=self.redis_url,
                        token=self.redis_token
                    )
                    self.enabled = True
                    logger.info("Upstash Redis client initialized successfully")
                except ImportError:
                    # Fallback to standard Redis client
                    logger.warning("upstash-redis package not found, using standard Redis client")
                    self.redis_client = Redis.from_url(
                        self.redis_url,
                        decode_responses=True,
                        socket_connect_timeout=5,
                        socket_timeout=5
                    )
                    self.enabled = True
                    logger.info("Standard Redis client initialized successfully")
            else:
                # Standard Redis connection
                self.redis_client = Redis.from_url(
                    self.redis_url,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5
                )
                self.enabled = True
                logger.info("Redis client initialized successfully")
                
            # Test connection
            self.test_connection()
            
        except Exception as e:
            logger.error(f"Failed to initialize Redis client: {e}")
            self.enabled = False
    
    def test_connection(self) -> bool:
        """Test Redis connection."""
        if not self.enabled or not self.redis_client:
            return False
        
        try:
            self.redis_client.ping()
            logger.info("Redis connection test successful")
            return True
        except Exception as e:
            logger.error(f"Redis connection test failed: {e}")
            self.enabled = False
            return False
    
    def _generate_key(self, prefix: str, data: Any) -> str:
        """Generate cache key from prefix and data."""
        # Convert data to string and hash it
        data_str = json.dumps(data, sort_keys=True)
        data_hash = hashlib.md5(data_str.encode()).hexdigest()
        return f"{prefix}:{data_hash}"
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if not self.enabled:
            return None
        
        try:
            value = self.redis_client.get(key)
            if value:
                logger.debug(f"Cache hit: {key}")
                return json.loads(value) if isinstance(value, str) else value
            logger.debug(f"Cache miss: {key}")
            return None
        except Exception as e:
            logger.error(f"Cache get error for key {key}: {e}")
            return None
    
    def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> bool:
        """Set value in cache with optional TTL."""
        if not self.enabled:
            return False
        
        try:
            ttl = ttl or self.default_ttl
            value_str = json.dumps(value)
            
            if ttl:
                self.redis_client.setex(key, ttl, value_str)
            else:
                self.redis_client.set(key, value_str)
            
            logger.debug(f"Cache set: {key} (TTL: {ttl}s)")
            return True
        except Exception as e:
            logger.error(f"Cache set error for key {key}: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Delete key from cache."""
        if not self.enabled:
            return False
        
        try:
            self.redis_client.delete(key)
            logger.debug(f"Cache delete: {key}")
            return True
        except Exception as e:
            logger.error(f"Cache delete error for key {key}: {e}")
            return False
    
    def clear_pattern(self, pattern: str) -> int:
        """Clear all keys matching pattern."""
        if not self.enabled:
            return 0
        
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                deleted = self.redis_client.delete(*keys)
                logger.info(f"Cache cleared: {deleted} keys matching {pattern}")
                return deleted
            return 0
        except Exception as e:
            logger.error(f"Cache clear pattern error for {pattern}: {e}")
            return 0
    
    def clear_all(self) -> bool:
        """Clear all cache (use with caution in production)."""
        if not self.enabled:
            return False
        
        try:
            self.redis_client.flushdb()
            logger.warning("All cache cleared")
            return True
        except Exception as e:
            logger.error(f"Cache clear all error: {e}")
            return False


# ============================================
# Global Cache Instance
# ============================================

# Create global cache manager instance
cache_manager = CacheManager()


# ============================================
# Cache Helper Functions
# ============================================

def cache_job_data(job_id: str, job_data: dict, ttl: Optional[int] = None) -> bool:
    """Cache job data."""
    key = f"job:{job_id}"
    return cache_manager.set(key, job_data, ttl)


def get_cached_job(job_id: str) -> Optional[dict]:
    """Get cached job data."""
    key = f"job:{job_id}"
    return cache_manager.get(key)


def cache_match_result(cv_hash: str, job_id: str, result: dict, ttl: Optional[int] = None) -> bool:
    """Cache match result."""
    key = f"match:{cv_hash}:{job_id}"
    return cache_manager.set(key, result, ttl)


def get_cached_match(cv_hash: str, job_id: str) -> Optional[dict]:
    """Get cached match result."""
    key = f"match:{cv_hash}:{job_id}"
    return cache_manager.get(key)


def cache_skills_extraction(text_hash: str, skills: list, ttl: Optional[int] = None) -> bool:
    """Cache extracted skills."""
    key = f"skills:{text_hash}"
    return cache_manager.set(key, skills, ttl)


def get_cached_skills(text_hash: str) -> Optional[list]:
    """Get cached skills extraction."""
    key = f"skills:{text_hash}"
    return cache_manager.get(key)


def cache_jobs_list(jobs: list, ttl: Optional[int] = None) -> bool:
    """Cache jobs list."""
    key = "jobs:all"
    return cache_manager.set(key, jobs, ttl)


def get_cached_jobs_list() -> Optional[list]:
    """Get cached jobs list."""
    key = "jobs:all"
    return cache_manager.get(key)


def clear_job_cache(job_id: Optional[str] = None) -> int:
    """Clear job-related cache."""
    if job_id:
        pattern = f"job:{job_id}*"
    else:
        pattern = "job:*"
    return cache_manager.clear_pattern(pattern)


def clear_match_cache() -> int:
    """Clear all match results cache."""
    return cache_manager.clear_pattern("match:*")


def generate_text_hash(text: str) -> str:
    """Generate hash for text content."""
    return hashlib.md5(text.encode()).hexdigest()


# ============================================
# Cache Decorator
# ============================================

def cached(prefix: str, ttl: Optional[int] = None):
    """
    Decorator for caching function results.
    
    Usage:
        @cached(prefix="my_function", ttl=300)
        def my_function(arg1, arg2):
            # expensive operation
            return result
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            if not cache_manager.enabled:
                return func(*args, **kwargs)
            
            # Generate cache key from function args
            cache_key = cache_manager._generate_key(
                f"{prefix}:{func.__name__}",
                {"args": args, "kwargs": kwargs}
            )
            
            # Try to get from cache
            cached_result = cache_manager.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache_manager.set(cache_key, result, ttl)
            
            return result
        
        return wrapper
    return decorator


# ============================================
# Cache Statistics
# ============================================

def get_cache_stats() -> dict:
    """Get cache statistics."""
    if not cache_manager.enabled:
        return {"enabled": False, "message": "Cache not available"}
    
    try:
        info = cache_manager.redis_client.info()
        return {
            "enabled": True,
            "connected": True,
            "used_memory": info.get("used_memory_human", "N/A"),
            "total_keys": cache_manager.redis_client.dbsize(),
            "hits": info.get("keyspace_hits", 0),
            "misses": info.get("keyspace_misses", 0),
            "hit_rate": round(
                info.get("keyspace_hits", 0) / 
                max(info.get("keyspace_hits", 0) + info.get("keyspace_misses", 0), 1) * 100,
                2
            )
        }
    except Exception as e:
        logger.error(f"Failed to get cache stats: {e}")
        return {"enabled": True, "connected": False, "error": str(e)}


# ============================================
# Initialize Cache on Import
# ============================================

# Test connection on module import
if cache_manager.enabled:
    cache_manager.test_connection()
