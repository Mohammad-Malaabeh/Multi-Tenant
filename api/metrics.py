"""
Prometheus metrics for monitoring application performance and business metrics.
"""
from prometheus_client import Counter, Histogram, Gauge, Info
import time

                 
http_request_total = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

http_request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency',
    ['method', 'endpoint']
)

                  
organization_total = Gauge(
    'organizations_total',
    'Total number of organizations'
)

active_users = Gauge(
    'active_users_total',
    'Total number of active users'
)

project_total = Gauge(
    'projects_total',
    'Total number of projects',
    ['organization']
)

task_total = Gauge(
    'tasks_total',
    'Total number of tasks',
    ['status']
)

                        
subscription_total = Gauge(
    'subscriptions_total',
    'Total active subscriptions',
    ['plan']
)

revenue_total = Gauge(
    'revenue_total_usd',
    'Total revenue in USD'
)

                
celery_task_total = Counter(
    'celery_tasks_total',
    'Total Celery tasks',
    ['task_name', 'status']
)

celery_task_duration = Histogram(
    'celery_task_duration_seconds',
    'Celery task duration',
    ['task_name']
)

                   
websocket_connections = Gauge(
    'websocket_connections_active',
    'Active WebSocket connections',
    ['organization']
)

                  
db_query_duration = Histogram(
    'db_query_duration_seconds',
    'Database query duration',
    ['query_type']
)

                  
app_info = Info('app_info', 'Application information')
app_info.info({
    'version': '1.0.0',
    'environment': 'production'
})


class MetricsMiddleware:
    """Middleware to track HTTP request metrics."""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        start_time = time.time()
        
        response = self.get_response(request)
        
                       
        duration = time.time() - start_time
        method = request.method
        endpoint = request.path
        status = response.status_code
        
        http_request_total.labels(
            method=method,
            endpoint=endpoint,
            status=status
        ).inc()
        
        http_request_duration.labels(
            method=method,
            endpoint=endpoint
        ).observe(duration)
        
        return response
