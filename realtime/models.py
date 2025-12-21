from django.db import models
from django.contrib.auth import get_user_model
from organizations.models import Organization
from projects.models import Project
from tasks.models import Task
import uuid

User = get_user_model()


class OnlineUser(models.Model):
    """Track online users for presence functionality"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='online_status')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='online_users')
    channel_name = models.CharField(max_length=255, help_text="WebSocket channel name")
    last_seen = models.DateTimeField(auto_now=True)
    is_online = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ('user', 'organization')
        indexes = [
            models.Index(fields=['organization', 'is_online']),
            models.Index(fields=['last_seen']),
        ]

    def __str__(self):
        return f"{self.user.email} in {self.organization.name}"


class TypingIndicator(models.Model):
    """Track typing indicators for real-time collaboration"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='typing_activities')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='typing_indicators')
    
                              
    task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True, related_name='typing_indicators')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, null=True, blank=True, related_name='typing_indicators')
    
    is_typing = models.BooleanField(default=True)
    started_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['organization', 'task', 'is_typing']),
            models.Index(fields=['organization', 'project', 'is_typing']),
            models.Index(fields=['updated_at']),
        ]

    def __str__(self):
        target = self.task or self.project
        return f"{self.user.email} typing on {target}"


class WebSocketConnection(models.Model):
    """Track WebSocket connections for monitoring and analytics"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='websocket_connections')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='websocket_connections')
    channel_name = models.CharField(max_length=255, unique=True)
    consumer_type = models.CharField(max_length=50)                                       
    connected_at = models.DateTimeField(auto_now_add=True)
    disconnected_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
                         
    user_agent = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['organization', 'is_active']),
            models.Index(fields=['user', 'connected_at']),
            models.Index(fields=['consumer_type']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.consumer_type} in {self.organization.name}"


class Notification(models.Model):
    """Real-time notifications for users"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='notifications')
    
    NOTIFICATION_TYPES = [
        ('task_assigned', 'Task Assigned'),
        ('task_updated', 'Task Updated'),
        ('comment_added', 'Comment Added'),
        ('project_updated', 'Project Updated'),
        ('system_announcement', 'System Announcement'),
        ('user_mentioned', 'User Mentioned'),
        ('org_join_request', 'Organization Join Request'),
        ('org_join_approved', 'Organization Join Approved'),
        ('org_join_rejected', 'Organization Join Rejected'),
    ]
    
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    
                              
    task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
                     
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['organization', 'notification_type']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} for {self.user.email}"


class ActivityLog(models.Model):
    """Log real-time activities for analytics"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activity_logs')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='activity_logs')
    
    ACTIVITY_TYPES = [
        ('task_create', 'Task Created'),
        ('task_update', 'Task Updated'),
        ('task_delete', 'Task Deleted'),
        ('comment_add', 'Comment Added'),
        ('comment_update', 'Comment Updated'),
        ('comment_delete', 'Comment Deleted'),
        ('project_create', 'Project Created'),
        ('project_update', 'Project Updated'),
        ('project_delete', 'Project Deleted'),
        ('user_login', 'User Login'),
        ('user_logout', 'User Logout'),
    ]
    
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    description = models.TextField()
    
                     
    task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True, related_name='activity_logs')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, null=True, blank=True, related_name='activity_logs')
    
              
    metadata = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['organization', 'activity_type']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_activity_type_display()} by {self.user.email}"
