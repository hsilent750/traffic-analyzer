"""
Database Optimization & Indexing
Creates indexes for better performance
"""

from app.database.mongo import get_db
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


def create_all_indexes():
    """
    Create all database indexes for optimal performance
    Call this once during application startup
    """
    db = get_db()
    
    # Users collection indexes
    db.users.create_index([("email", 1)], unique=True)
    logger.info("✓ Created unique index on users.email")
    
    # Roads collection indexes
    db.roads.create_index([("name", 1)])
    logger.info("✓ Created index on roads.name")
    
    # Traffic records indexes
    # Most common query: get records by timestamp (newest first)
    db.traffic_records.create_index([("timestamp", -1)])
    logger.info("✓ Created index on traffic_records.timestamp")
    
    # Compound index for road + timestamp queries
    db.traffic_records.create_index([("road_id", 1), ("timestamp", -1)])
    logger.info("✓ Created compound index on traffic_records.road_id + timestamp")
    
    # Index for filtering by congestion level
    db.traffic_records.create_index([("congestion_level", 1)])
    logger.info("✓ Created index on traffic_records.congestion_level")
    
    # TTL index to automatically delete old records after 30 days
    db.traffic_records.create_index(
        [("timestamp", 1)],
        expireAfterSeconds=30*24*60*60
    )
    logger.info("✓ Created TTL index on traffic_records.timestamp (30 days)")
    
    # Incidents collection indexes
    db.incidents.create_index([("timestamp", -1)])
    logger.info("✓ Created index on incidents.timestamp")
    
    db.incidents.create_index([("incident_type", 1)])
    logger.info("✓ Created index on incidents.incident_type")
    
    # Geospatial index for location searches (if using 2dsphere)
    try:
        db.roads.create_index([("location", "2dsphere")])
        logger.info("✓ Created geospatial index on roads.location")
    except:
        logger.warning("Could not create 2dsphere index on roads.location")
    
    logger.info("✅ All indexes created successfully")


def get_index_stats():
    """
    Get statistics about database indexes
    Useful for performance monitoring
    """
    db = get_db()
    
    collections = ['users', 'roads', 'traffic_records', 'incidents']
    stats = {}
    
    for collection_name in collections:
        collection = db[collection_name]
        try:
            index_info = collection.list_indexes()
            stats[collection_name] = {
                'document_count': collection.count_documents({}),
                'indexes': list(index_info)
            }
        except Exception as e:
            stats[collection_name] = {'error': str(e)}
    
    return stats


def optimize_query_performance():
    """
    Tips for optimizing query performance:
    
    1. Always use indexes for filtering and sorting
    2. Use projection to fetch only needed fields
    3. Use aggregation for complex queries
    4. Use batch operations for multiple inserts/updates
    5. Monitor slow queries
    """
    pass


# Performance benchmarks
PERFORMANCE_TARGETS = {
    "list_all_roads": "< 50ms",
    "get_kpi_summary": "< 100ms",
    "add_traffic_record": "< 50ms",
    "get_traffic_records": "< 100ms for 100 records",
    "generate_report": "< 500ms",
}
