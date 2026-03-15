"""
Redis Caching Layer for Traffic Analyzer
Provides decorator-based caching with automatic TTL management
Installation: pip install redis
"""

import json
import redis
import asyncio
from typing import Any, Callable, Optional
from functools import wraps
import logging
from datetime import timedelta

logger = logging.getLogger(__name__)


class CacheClient:
    """Singleton Redis cache client"""
    
    _instance: Optional[redis.Redis] = None
    
    @classmethod
    def get_instance(cls, host: str = "localhost", port: int = 6379, db: int = 0):
        """Get or create Redis connection"""
        if cls._instance is None:
            try:
                cls._instance = redis.Redis(
                    host=host,
                    port=port,
                    db=db,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_keepalive=True
                )
                # Test connection
                cls._instance.ping()
                logger.info("Redis connection established")
            except redis.ConnectionError:
                logger.warning("Redis connection failed - caching disabled")
                cls._instance = None
        
        return cls._instance
    
    @classmethod
    def close(cls):
        """Close Redis connection"""
        if cls._instance:
            cls._instance.close()
            cls._instance = None


def cache_result(ttl_seconds: int = 60, key_prefix: str = ""):
    """
    Decorator for caching function results
    
    Args:
        ttl_seconds: Cache time-to-live in seconds
        key_prefix: Prefix for cache keys
    
    Usage:
        @cache_result(ttl_seconds=300, key_prefix="traffic")
        async def get_traffic_summary():
            return {"vehicles": 150, "speed": 45}
    """
    
    def decorator(func: Callable):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            redis_client = CacheClient.get_instance()
            
            if not redis_client:
                # If Redis unavailable, execute function directly
                return await func(*args, **kwargs)
            
            # Generate cache key from function name and arguments
            cache_key = _generate_cache_key(func.__name__, args, kwargs, key_prefix)
            
            try:
                # Try to get from cache
                cached_result = redis_client.get(cache_key)
                
                if cached_result:
                    logger.debug(f"Cache hit: {cache_key}")
                    return json.loads(cached_result)
                
            except Exception as e:
                logger.warning(f"Cache retrieval error: {e}")
            
            # Cache miss - execute function
            logger.debug(f"Cache miss: {cache_key}")
            result = await func(*args, **kwargs)
            
            try:
                # Store in cache
                redis_client.setex(
                    cache_key,
                    ttl_seconds,
                    json.dumps(result, default=str)
                )
            except Exception as e:
                logger.warning(f"Cache storage error: {e}")
            
            return result
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            redis_client = CacheClient.get_instance()
            
            if not redis_client:
                return func(*args, **kwargs)
            
            cache_key = _generate_cache_key(func.__name__, args, kwargs, key_prefix)
            
            try:
                cached_result = redis_client.get(cache_key)
                
                if cached_result:
                    logger.debug(f"Cache hit: {cache_key}")
                    return json.loads(cached_result)
                
            except Exception as e:
                logger.warning(f"Cache retrieval error: {e}")
            
            result = func(*args, **kwargs)
            
            try:
                redis_client.setex(
                    cache_key,
                    ttl_seconds,
                    json.dumps(result, default=str)
                )
            except Exception as e:
                logger.warning(f"Cache storage error: {e}")
            
            return result
        
        # Return appropriate wrapper based on function type
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


def cache_invalidate(pattern: str = ""):
    """
    Decorator to invalidate cache after function execution
    
    Args:
        pattern: Pattern to match cache keys to invalidate
    """
    
    def decorator(func: Callable):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            result = await func(*args, **kwargs)
            
            redis_client = CacheClient.get_instance()
            if redis_client and pattern:
                try:
                    keys_to_delete = redis_client.keys(pattern)
                    if keys_to_delete:
                        redis_client.delete(*keys_to_delete)
                        logger.debug(f"Invalidated {len(keys_to_delete)} cache keys")
                except Exception as e:
                    logger.warning(f"Cache invalidation error: {e}")
            
            return result
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            
            redis_client = CacheClient.get_instance()
            if redis_client and pattern:
                try:
                    keys_to_delete = redis_client.keys(pattern)
                    if keys_to_delete:
                        redis_client.delete(*keys_to_delete)
                        logger.debug(f"Invalidated {len(keys_to_delete)} cache keys")
                except Exception as e:
                    logger.warning(f"Cache invalidation error: {e}")
            
            return result
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


def _generate_cache_key(func_name: str, args: tuple, kwargs: dict, prefix: str = "") -> str:
    """
    Generate a cache key from function name and arguments
    
    Args:
        func_name: Function name
        args: Function positional arguments
        kwargs: Function keyword arguments
        prefix: Key prefix
    
    Returns:
        Cache key string
    """
    
    # Skip self/cls argument for methods
    args_list = list(args)
    if args_list and hasattr(args_list[0], '__class__'):
        args_list = args_list[1:]
    
    key_parts = [prefix or "cache", func_name]
    
    # Add string representation of arguments
    for arg in args_list:
        if isinstance(arg, (str, int, float, bool)):
            key_parts.append(str(arg))
    
    for k, v in kwargs.items():
        if isinstance(v, (str, int, float, bool)):
            key_parts.append(f"{k}={v}")
    
    return ":".join(key_parts)


class CacheStats:
    """Track cache performance metrics"""
    
    def __init__(self):
        self.hits = 0
        self.misses = 0
        self.errors = 0
    
    def hit(self):
        """Record cache hit"""
        self.hits += 1
    
    def miss(self):
        """Record cache miss"""
        self.misses += 1
    
    def error(self):
        """Record cache error"""
        self.errors += 1
    
    def hit_rate(self) -> float:
        """Calculate hit rate percentage"""
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return (self.hits / total) * 100
    
    def get_stats(self) -> dict:
        """Get cache statistics"""
        return {
            "hits": self.hits,
            "misses": self.misses,
            "errors": self.errors,
            "total": self.hits + self.misses,
            "hit_rate": self.hit_rate()
        }


# Global cache stats
cache_stats = CacheStats()


# Cache invalidation helpers
def invalidate_cache_pattern(pattern: str):
    """Manually invalidate cache keys matching pattern"""
    redis_client = CacheClient.get_instance()
    if redis_client:
        try:
            keys = redis_client.keys(pattern)
            if keys:
                redis_client.delete(*keys)
                logger.info(f"Invalidated {len(keys)} cache keys matching {pattern}")
                return len(keys)
        except Exception as e:
            logger.error(f"Error invalidating cache: {e}")
    return 0


def clear_cache():
    """Clear entire cache"""
    redis_client = CacheClient.get_instance()
    if redis_client:
        try:
            redis_client.flushdb()
            logger.info("Cache cleared")
            return True
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
    return False


def get_cache_info() -> dict:
    """Get Redis cache information"""
    redis_client = CacheClient.get_instance()
    if not redis_client:
        return {"status": "disconnected"}
    
    try:
        info = redis_client.info()
        return {
            "status": "connected",
            "used_memory": info.get("used_memory_human"),
            "connected_clients": info.get("connected_clients"),
            "total_commands": info.get("total_commands_processed"),
            "uptime_days": info.get("uptime_in_days"),
            "keys": redis_client.dbsize()
        }
    except Exception as e:
        logger.error(f"Error getting cache info: {e}")
        return {"status": "error", "error": str(e)}


if __name__ == "__main__":
    # Example usage
    import asyncio
    
    # Test caching decorator
    @cache_result(ttl_seconds=60, key_prefix="example")
    async def fetch_data(road_id: str):
        """Simulate expensive operation"""
        await asyncio.sleep(2)  # Simulate database query
        return {"road_id": road_id, "vehicles": 150}
    
    
    async def main():
        # Initialize cache
        CacheClient.get_instance("localhost", 6379, 0)
        
        # First call - will cache
        result1 = await fetch_data("road_1")
        print(f"First call: {result1}")
        
        # Second call - from cache
        result2 = await fetch_data("road_1")
        print(f"Second call (cached): {result2}")
        
        # Invalidate cache
        invalidate_cache_pattern("example:*")
        
        # Third call - cache miss
        result3 = await fetch_data("road_1")
        print(f"Third call (after invalidation): {result3}")
        
        # Get cache stats
        print(f"\nCache info: {get_cache_info()}")
    
    
    asyncio.run(main())
