from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Notification, ActivityLog, OnlineUser, TypingIndicator

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Simple user serializer for real-time data"""
    name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'name']
    
    def get_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for notifications"""
    user = UserSerializer(read_only=True)
    task_title = serializers.CharField(source='task.title', read_only=True)
    project_name = serializers.CharField(source='project.name', read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'organization', 'notification_type', 'title', 'message',
            'task', 'project', 'task_title', 'project_name', 'is_read', 'read_at',
            'created_at', 'metadata'
        ]
        read_only_fields = ['id', 'user', 'organization', 'created_at', 'read_at']


class ActivityLogSerializer(serializers.ModelSerializer):
    """Serializer for activity logs"""
    user = UserSerializer(read_only=True)
    task_title = serializers.CharField(source='task.title', read_only=True)
    project_name = serializers.CharField(source='project.name', read_only=True)
    
    class Meta:
        model = ActivityLog
        fields = [
            'id', 'user', 'organization', 'activity_type', 'description',
            'task', 'project', 'task_title', 'project_name', 'metadata',
            'ip_address', 'user_agent', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'organization', 'created_at']


class OnlineUserSerializer(serializers.ModelSerializer):
    """Serializer for online users"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = OnlineUser
        fields = ['id', 'user', 'organization', 'channel_name', 'last_seen', 'is_online']
        read_only_fields = ['id', 'user', 'organization', 'channel_name', 'last_seen']


class TypingIndicatorSerializer(serializers.ModelSerializer):
    """Serializer for typing indicators"""
    user = UserSerializer(read_only=True)
    task_title = serializers.CharField(source='task.title', read_only=True)
    project_name = serializers.CharField(source='project.name', read_only=True)
    
    class Meta:
        model = TypingIndicator
        fields = [
            'id', 'user', 'organization', 'task', 'project', 'task_title', 
            'project_name', 'is_typing', 'started_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'organization', 'started_at', 'updated_at']


class WebSocketConnectionSerializer(serializers.ModelSerializer):
    """Serializer for WebSocket connections"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = OnlineUser                                                                        
        fields = [
            'id', 'user', 'organization', 'channel_name', 'consumer_type',
            'connected_at', 'disconnected_at', 'is_active', 'user_agent', 'ip_address'
        ]
        read_only_fields = ['id', 'user', 'organization', 'channel_name', 'connected_at']


                               
class TypingMessageSerializer(serializers.Serializer):
    """Serializer for typing indicator messages"""
    is_typing = serializers.BooleanField()
    task_id = serializers.UUIDField(required=False)
    project_id = serializers.UUIDField(required=False)


class PresenceMessageSerializer(serializers.Serializer):
    """Serializer for presence messages"""
    user_id = serializers.UUIDField()
    user_email = serializers.EmailField()
    user_name = serializers.CharField()
    timestamp = serializers.DateTimeField()


class TaskUpdateMessageSerializer(serializers.Serializer):
    """Serializer for task update messages"""
    task_id = serializers.UUIDField()
    task_title = serializers.CharField()
    project_id = serializers.UUIDField()
    status = serializers.CharField()
    assigned_to = UserSerializer(required=False, allow_null=True)
    updated_by = UserSerializer(required=False, allow_null=True)
    timestamp = serializers.DateTimeField()


class CommentMessageSerializer(serializers.Serializer):
    """Serializer for comment messages"""
    comment_id = serializers.UUIDField()
    task_id = serializers.UUIDField()
    content = serializers.CharField()
    author = UserSerializer()
    created_at = serializers.DateTimeField()
    timestamp = serializers.DateTimeField()


                            
class BulkNotificationReadSerializer(serializers.Serializer):
    """Serializer for bulk marking notifications as read"""
    notification_ids = serializers.ListField(
        child=serializers.UUIDField(),
        required=False,
        help_text="List of notification IDs to mark as read. If empty, marks all as read."
    )


class ActivityFilterSerializer(serializers.Serializer):
    """Serializer for activity log filtering"""
    activity_type = serializers.ChoiceField(
        choices=ActivityLog.ACTIVITY_TYPES,
        required=False
    )
    user_id = serializers.UUIDField(required=False)
    date_from = serializers.DateTimeField(required=False)
    date_to = serializers.DateTimeField(required=False)
    limit = serializers.IntegerField(default=50, min_value=1, max_value=1000)
