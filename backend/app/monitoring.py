"""
Advanced Monitoring & Observability
Tracks metrics, logs, and performance data
"""

import time
import logging
from fastapi import Request
from datetime import datetime
from typing import Dict, List
from collections import defaultdict

logger = logging.getLogger(__name__)


class MetricsCollector:
    """Collects request metrics and performance data"""
    
    def __init__(self):
        self.request_counts: Dict[str, int] = defaultdict(int)
        self.request_durations: Dict[str, List[float]] = defaultdict(list)
        self.error_counts: Dict[str, int] = defaultdict(int)
        self.start_time = datetime.utcnow()
    
    def record_request(self, method: str, endpoint: str, duration: float, status_code: int):
        """Record a request metric"""
        key = f"{method}:{endpoint}"
        self.request_counts[key] += 1
        self.request_durations[key].append(duration)
        
        if status_code >= 400:
            self.error_counts[key] += 1
        
        # Log slow requests
        if duration > 1.0:
            logger.warning(f"Slow request: {method} {endpoint} took {duration:.2f}s")
    
    def get_metrics(self) -> dict:
        """Get current metrics snapshot"""
        total_requests = sum(self.request_counts.values())
        total_errors = sum(self.error_counts.values())
        
        # Calculate averages
        endpoint_stats = {}
        for key in self.request_counts:
            durations = self.request_durations[key]
            if durations:
                endpoint_stats[key] = {
                    "count": self.request_counts[key],
                    "errors": self.error_counts.get(key, 0),
                    "avg_duration_ms": sum(durations) / len(durations) * 1000,
                    "max_duration_ms": max(durations) * 1000,
                    "min_duration_ms": min(durations) * 1000,
                }
        
        uptime = (datetime.utcnow() - self.start_time).total_seconds()
        
        return {
            "total_requests": total_requests,
            "total_errors": total_errors,
            "error_rate": (total_errors / total_requests * 100) if total_requests > 0 else 0,
            "uptime_seconds": uptime,
            "endpoints": endpoint_stats
        }
    
    def reset(self):
        """Reset metrics"""
        self.request_counts.clear()
        self.request_durations.clear()
        self.error_counts.clear()
        self.start_time = datetime.utcnow()


# Global metrics instance
metrics = MetricsCollector()


async def monitoring_middleware(request: Request, call_next):
    """
    Middleware to collect request metrics
    Add to main.py as:
        app.middleware("http")(monitoring_middleware)
    """
    start_time = time.time()
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration = time.time() - start_time
    
    # Record metrics
    metrics.record_request(
        method=request.method,
        endpoint=request.url.path,
        duration=duration,
        status_code=response.status_code
    )
    
    # Add performance headers
    response.headers["X-Process-Time"] = str(duration)
    response.headers["X-Metrics-Recorded"] = "true"
    
    return response


def setup_logging():
    """Configure structured logging"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/app.log'),
            logging.StreamHandler()
        ]
    )
