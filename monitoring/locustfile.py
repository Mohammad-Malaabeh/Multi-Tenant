"""
Load testing configuration using Locust.
Run with: locust -f monitoring/locustfile.py --host=http://localhost:8000
"""
from locust import HttpUser, task, between
import json


class MultiTenantUser(HttpUser):
    """Simulate a multi-tenant SaaS user."""
    
    wait_time = between(1, 3)                                     
    
    def on_start(self):
        """Login and get JWT token."""
                                 
        self.email = "test@example.com"
        self.password = "testpassword123"
        self.org_slug = "test-org"
        
                                
        response = self.client.post("/api/auth/login/", json={
            "email": self.email,
            "password": self.password
        })
        
        if response.status_code == 200:
            data = response.json()
            self.token = data.get("access")
            self.headers = {
                "Authorization": f"Bearer {self.token}",
                "X-Organization-Slug": self.org_slug
            }
        else:
            self.token = None
            self.headers = {"X-Organization-Slug": self.org_slug}
    
    @task(3)
    def list_projects(self):
        """List projects (most common action)."""
        if self.token:
            self.client.get("/api/projects/", headers=self.headers)
    
    @task(2)
    def list_tasks(self):
        """List tasks."""
        if self.token:
            self.client.get("/api/tasks/", headers=self.headers)
    
    @task(1)
    def create_task(self):
        """Create a new task."""
        if self.token:
            self.client.post("/api/tasks/", 
                json={
                    "title": "Load test task",
                    "description": "Created during load testing",
                    "status": "todo"
                },
                headers=self.headers
            )
    
    @task(1)
    def get_profile(self):
        """Get user profile."""
        if self.token:
            self.client.get("/api/auth/me/", headers=self.headers)
    
    @task(1)
    def health_check(self):
        """Check health endpoint."""
        self.client.get("/health/")


class AnonymousUser(HttpUser):
    """Simulate anonymous/unauthenticated user."""
    
    wait_time = between(2, 5)
    
    @task(5)
    def health_check(self):
        """Check health endpoint."""
        self.client.get("/health/")
    
    @task(1)
    def api_docs(self):
        """Access API documentation."""
        self.client.get("/api/schema/swagger-ui/")
    
    @task(1)
    def metrics(self):
        """Access metrics endpoint."""
        self.client.get("/metrics/")
