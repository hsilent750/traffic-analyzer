"""
Load Testing Suite for Traffic Analyzer
Uses Locust to simulate user load and measure performance
Run with: locust -f backend/tests/load_test.py --host=http://localhost:8000 -u 100 -r 10 -t 5m
"""

from locust import HttpUser, task, between, events
import json
import time
import csv
from datetime import datetime


class TrafficAnalyzerUser(HttpUser):
    """Simulated user of the Traffic Analyzer application"""
    
    wait_time = between(1, 3)  # Wait 1-3 seconds between tasks
    
    def on_start(self):
        """Setup: Register and login before running tasks"""
        # Register new user
        email = f"testuser_{int(time.time() * 1000)}_user@example.com"
        self.user_email = email
        
        register_response = self.client.post(
            "/api/users/register",
            json={"email": email, "password": "LoadTest123!"},
            name="/api/users/register"
        )
        
        if register_response.status_code == 200:
            # Login
            login_response = self.client.post(
                "/api/users/login",
                json={"username": email, "password": "LoadTest123!"},
                name="/api/users/login",
                auth_user=email
            )
            
            if login_response.status_code == 200:
                self.token = login_response.json().get("token")
                self.headers = {"Authorization": f"Bearer {self.token}"}
            else:
                self.token = None
                self.headers = {}
        else:
            # User exists, try login
            login_response = self.client.post(
                "/api/users/login",
                json={"username": email, "password": "LoadTest123!"},
                name="/api/users/login"
            )
            
            if login_response.status_code == 200:
                self.token = login_response.json().get("token")
                self.headers = {"Authorization": f"Bearer {self.token}"}
            else:
                self.token = None
                self.headers = {}
    
    @task(3)
    def get_roads(self):
        """Task: Fetch list of roads - weight 3"""
        self.client.get(
            "/api/traffic/roads",
            headers=self.headers,
            name="/api/traffic/roads"
        )
    
    @task(2)
    def get_traffic_records(self):
        """Task: Fetch traffic records - weight 2"""
        self.client.get(
            "/api/traffic/records",
            headers=self.headers,
            name="/api/traffic/records"
        )
    
    @task(1)
    def create_traffic_record(self):
        """Task: Create new traffic record - weight 1"""
        # In a real scenario, we'd use actual road IDs
        self.client.post(
            "/api/traffic/records",
            json={
                "road_id": "test_road_1",
                "vehicle_count": 145,
                "average_speed": 42.5,
                "incident_type": "none"
            },
            headers=self.headers,
            name="/api/traffic/records [POST]"
        )
    
    @task(2)
    def health_check(self):
        """Task: Check application health - weight 2"""
        self.client.get(
            "/api/health",
            name="/api/health"
        )
    
    @task(1)
    def get_analytics(self):
        """Task: Fetch analytics dashboard - weight 1"""
        self.client.get(
            "/api/traffic/kpi/summary",
            headers=self.headers,
            name="/api/traffic/kpi/summary"
        )


class AdminUser(HttpUser):
    """Simulated admin user with elevated permissions"""
    
    wait_time = between(2, 5)
    weight = 1  # Only 1 admin per 10 regular users
    
    def on_start(self):
        """Setup: Admin registration and login"""
        email = f"admin_{int(time.time() * 1000)}_admin@example.com"
        self.user_email = email
        
        register_response = self.client.post(
            "/api/users/register",
            json={"email": email, "password": "AdminPass123!", "role": "admin"},
            name="/api/users/register"
        )
        
        if register_response.status_code in [200, 400]:  # 400 if user exists
            login_response = self.client.post(
                "/api/users/login",
                json={"username": email, "password": "AdminPass123!"},
                name="/api/users/login [admin]"
            )
            
            if login_response.status_code == 200:
                self.token = login_response.json().get("token")
                self.headers = {"Authorization": f"Bearer {self.token}"}
            else:
                self.token = None
                self.headers = {}
    
    @task(2)
    def get_detailed_health(self):
        """Task: Get detailed health metrics"""
        self.client.get(
            "/api/health/detailed",
            headers=self.headers,
            name="/api/health/detailed [admin]"
        )
    
    @task(3)
    def manage_roads(self):
        """Task: Create or read roads"""
        self.client.get(
            "/api/traffic/roads",
            headers=self.headers,
            name="/api/traffic/roads [admin]"
        )
    
    @task(1)
    def create_road(self):
        """Task: Create new road"""
        self.client.post(
            "/api/traffic/roads",
            json={
                "name": f"Test Road {int(time.time() * 1000)}",
                "location": "-1.2867, 36.8172",
                "road_type": "urban"
            },
            headers=self.headers,
            name="/api/traffic/roads [POST admin]"
        )


# Performance monitoring
class PerformanceStats:
    """Track performance metrics throughout the load test"""
    
    def __init__(self):
        self.response_times = []
        self.errors = []
        self.start_time = time.time()
    
    def record_response(self, response_time, status_code):
        """Record individual response"""
        self.response_times.append(response_time)
        if status_code >= 400:
            self.errors.append((status_code, time.time()))
    
    def get_percentile(self, percentile):
        """Calculate response time percentile"""
        if not self.response_times:
            return 0
        sorted_times = sorted(self.response_times)
        index = int(len(sorted_times) * (percentile / 100))
        return sorted_times[min(index, len(sorted_times) - 1)]
    
    def get_summary(self):
        """Get performance summary"""
        if not self.response_times:
            return {}
        
        return {
            "total_requests": len(self.response_times),
            "total_errors": len(self.errors),
            "error_rate": len(self.errors) / len(self.response_times) * 100,
            "min_response_time": min(self.response_times),
            "max_response_time": max(self.response_times),
            "avg_response_time": sum(self.response_times) / len(self.response_times),
            "p50_response_time": self.get_percentile(50),
            "p95_response_time": self.get_percentile(95),
            "p99_response_time": self.get_percentile(99),
            "duration_seconds": time.time() - self.start_time
        }


# Global stats instance
stats = PerformanceStats()


# Event handlers
@events.request.add_listener
def on_request(request_type, name, response_time, response_length, response, context, exception, **kwargs):
    """Record each request for performance analysis"""
    if exception:
        stats.record_response(response_time, 500)
    else:
        stats.record_response(response_time, response.status_code if response else 500)


@events.quitting.add_listener
def on_locust_quit(environment, **kwargs):
    """Generate performance report when test completes"""
    summary = stats.get_summary()
    
    print("\n" + "="*60)
    print("LOAD TEST PERFORMANCE SUMMARY")
    print("="*60)
    
    print(f"\nTotal Requests: {summary.get('total_requests', 0)}")
    print(f"Total Errors: {summary.get('total_errors', 0)}")
    print(f"Error Rate: {summary.get('error_rate', 0):.2f}%")
    
    print(f"\nResponse Times (ms):")
    print(f"  Min: {summary.get('min_response_time', 0):.2f}")
    print(f"  Max: {summary.get('max_response_time', 0):.2f}")
    print(f"  Average: {summary.get('avg_response_time', 0):.2f}")
    print(f"  P50 (Median): {summary.get('p50_response_time', 0):.2f}")
    print(f"  P95: {summary.get('p95_response_time', 0):.2f}")
    print(f"  P99: {summary.get('p99_response_time', 0):.2f}")
    
    print(f"\nTest Duration: {summary.get('duration_seconds', 0):.2f} seconds")
    
    # Recommendations based on performance
    print(f"\nPerformance Assessment:")
    
    if summary.get('p95_response_time', 0) < 200:
        print("  ✓ P95 response time < 200ms - EXCELLENT")
    elif summary.get('p95_response_time', 0) < 500:
        print("  ~ P95 response time < 500ms - GOOD")
    else:
        print("  ✗ P95 response time > 500ms - NEEDS OPTIMIZATION")
    
    if summary.get('error_rate', 0) < 1:
        print("  ✓ Error rate < 1% - EXCELLENT")
    elif summary.get('error_rate', 0) < 5:
        print("  ~ Error rate < 5% - ACCEPTABLE")
    else:
        print("  ✗ Error rate > 5% - CRITICAL")
    
    print("\n" + "="*60)
    
    # Write detailed report to CSV
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"load_test_report_{timestamp}.csv"
    
    try:
        with open(report_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Metric", "Value"])
            for key, value in summary.items():
                if isinstance(value, float):
                    writer.writerow([key, f"{value:.2f}"])
                else:
                    writer.writerow([key, value])
        
        print(f"\nDetailed report saved to: {report_file}")
    except Exception as e:
        print(f"\nWarning: Could not save report file: {e}")


if __name__ == "__main__":
    import os
    print("Load testing module loaded successfully")
    print("\nUsage: locust -f backend/tests/load_test.py --host=http://localhost:8000")
    print("       locust -f backend/tests/load_test.py --host=http://localhost:8000 -u 100 -r 10 -t 5m")
    print("\nOptions:")
    print("  -u/--users: Number of concurrent users (default 1)")
    print("  -r/--spawn-rate: Users spawned per second (default 1)")
    print("  -t/--run-time: How long to run (default unlimited)")
    print("  -H/--host: Host to test against")
