"""
Realtime package for Django multi-tenant SaaS platform.

This package provides real-time functionality including:
- WebSocket consumers for live updates
- Presence tracking and typing indicators
- Real-time notifications
- Activity logging and analytics
- WebSocket connection management

Key components:
- consumers: WebSocket consumer classes for different real-time features
- models: Database models for tracking real-time data
- views: API views for notifications and activity logs
- routing: WebSocket URL routing configuration
"""

default_app_config = 'realtime.apps.RealtimeConfig'

              
__version__ = '1.0.0'
__author__ = 'Django Multi-Tenant Team'

                                                       
                                                                  
def get_online_users():
    """Get OnlineUser model"""
    from .models import OnlineUser
    return OnlineUser

def get_typing_indicator():
    """Get TypingIndicator model"""
    from .models import TypingIndicator
    return TypingIndicator

def get_websocket_connection():
    """Get WebSocketConnection model"""
    from .models import WebSocketConnection
    return WebSocketConnection

def get_notification():
    """Get Notification model"""
    from .models import Notification
    return Notification

def get_activity_log():
    """Get ActivityLog model"""
    from .models import ActivityLog
    return ActivityLog

def get_notification_viewset():
    """Get NotificationViewSet"""
    from .views import NotificationViewSet
    return NotificationViewSet

def get_activity_log_viewset():
    """Get ActivityLogViewSet"""
    from .views import ActivityLogViewSet
    return ActivityLogViewSet

def get_online_users_view():
    """Get OnlineUsersView"""
    from .views import OnlineUsersView
    return OnlineUsersView

def get_realtime_stats_view():
    """Get RealtimeStatsView"""
    from .views import RealtimeStatsView
    return RealtimeStatsView

def get_broadcast_functions():
    """Get broadcast helper functions"""
    from .views import broadcast_task_update, broadcast_comment_add, broadcast_user_presence
    return {
        'broadcast_task_update': broadcast_task_update,
        'broadcast_comment_add': broadcast_comment_add,
        'broadcast_user_presence': broadcast_user_presence
    }

__all__ = [
    'get_online_users',
    'get_typing_indicator', 
    'get_websocket_connection',
    'get_notification',
    'get_activity_log',
    'get_notification_viewset',
    'get_activity_log_viewset',
    'get_online_users_view',
    'get_realtime_stats_view',
    'get_broadcast_functions',
]