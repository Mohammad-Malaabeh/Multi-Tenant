from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from organizations.models import Organization, OrganizationMembership
from .models import OnlineUser, TypingIndicator, Notification, ActivityLog
from .serializers import NotificationSerializer, ActivityLogSerializer
from django.db.models import Q
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user notifications"""
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
                                                                                    
        org = getattr(self.request, 'organization', None)
        if not org:
            return Notification.objects.none()
        
        return Notification.objects.filter(
            user=self.request.user,
            organization=org
        )

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Mark all notifications as read for the user"""
        if not getattr(self, 'request', None):
            self.request = request

        org = getattr(self.request, 'organization', None) or getattr(request, 'organization', None)
        user = getattr(self.request, 'user', None) or getattr(request, 'user', None)
        if not org:
            return Response(
                {'detail': 'No organization selected'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if getattr(self.request, 'organization', None) is None:
            self.request.organization = org

        if getattr(self.request, 'user', None) is None and user is not None:
            self.request.user = user

        updated = self.get_queryset().filter(is_read=False).update(
            is_read=True,
            read_at=timezone.now()
        )
        
        return Response({
            'detail': f'Marked {updated} notifications as read',
            'count': updated
        })

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark a specific notification as read"""
        notification = self.get_object()
        notification.is_read = True
        notification.read_at = timezone.now()
        notification.save()
        
        return Response({
            'detail': 'Notification marked as read'
        })


class ActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for activity logs"""
    serializer_class = ActivityLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
                                                                
        org = getattr(self.request, 'organization', None)
        if not org:
            return ActivityLog.objects.none()
        
        queryset = ActivityLog.objects.filter(organization=org)
        
                                              
        activity_type = self.request.query_params.get('activity_type')
        if activity_type:
            queryset = queryset.filter(activity_type=activity_type)
        
                                     
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
                                           
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        if date_from:
            queryset = queryset.filter(created_at__gte=date_from)
        if date_to:
            queryset = queryset.filter(created_at__lte=date_to)
        
        return queryset


class OnlineUsersView:
    """View to get online users in an organization"""
    
    @staticmethod
    def get_online_users(organization):
        """Get list of online users for an organization"""
        cutoff = timezone.now() - timedelta(minutes=5)                                          
        
        online_users = OnlineUser.objects.filter(
            organization=organization,
            is_online=True,
            last_seen__gte=cutoff
        ).select_related('user').order_by('last_seen')
        
        return [
            {
                'user_id': str(online.user.id),
                'email': online.user.email,
                'name': f"{online.user.first_name} {online.user.last_name}".strip(),
                'last_seen': online.last_seen.isoformat(),
                'channel_name': online.channel_name
            }
            for online in online_users
        ]
    
    @staticmethod
    def get_typing_indicators(organization):
        """Get current typing indicators for an organization"""
        cutoff = timezone.now() - timedelta(minutes=1)                                          
        
        typing_indicators = TypingIndicator.objects.filter(
            organization=organization,
            is_typing=True,
            updated_at__gte=cutoff
        ).select_related('user', 'task', 'project').order_by('updated_at')
        
        return [
            {
                'user_id': str(typing.user.id),
                'user_email': typing.user.email,
                'user_name': f"{typing.user.first_name} {typing.user.last_name}".strip(),
                'task_id': str(typing.task.id) if typing.task else None,
                'project_id': str(typing.project.id) if typing.project else None,
                'target_type': 'task' if typing.task else 'project' if typing.project else None,
                'target_name': typing.task.title if typing.task else typing.project.name if typing.project else None,
                'started_at': typing.started_at.isoformat()
            }
            for typing in typing_indicators
        ]


class RealtimeStatsView:
    """View to get real-time statistics for an organization"""
    
    @staticmethod
    def get_organization_stats(organization):
        """Get real-time statistics for an organization"""
        cutoff = timezone.now() - timedelta(minutes=5)
        
                            
        online_count = OnlineUser.objects.filter(
            organization=organization,
            is_online=True,
            last_seen__gte=cutoff
        ).count()
        
                                      
        active_connections = OnlineUser.objects.filter(
            organization=organization,
            is_online=True
        ).count()
        
                                           
        recent_activity = ActivityLog.objects.filter(
            organization=organization,
            created_at__gte=timezone.now() - timedelta(hours=1)
        ).count()
        
                                    
        unread_notifications = Notification.objects.filter(
            organization=organization,
            is_read=False
        ).count()
        
        return {
            'online_users': online_count,
            'active_connections': active_connections,
            'recent_activity': recent_activity,
            'unread_notifications': unread_notifications,
            'timestamp': timezone.now().isoformat()
        }


                                                     
def broadcast_task_update(task, organization, message_type='task_update'):
    """Broadcast task update to relevant WebSocket connections"""
    channel_layer = get_channel_layer()
    
                                                   
    async_to_sync(channel_layer.group_send)(
        f'org_{organization.slug}_tasks',
        {
            'type': message_type,
            'data': {
                'task_id': str(task.id),
                'task_title': task.title,
                'project_id': str(task.project.id),
                'status': task.status,
                'assigned_to': {
                    'id': str(task.assigned_to.id),
                    'email': task.assigned_to.email
                } if task.assigned_to else None,
                'updated_by': {
                    'id': str(task.updated_by.id),
                    'email': task.updated_by.email
                } if task.updated_by else None,
                'timestamp': timezone.now().isoformat()
            }
        }
    )
    
                                                  
    async_to_sync(channel_layer.group_send)(
        f'org_{organization.slug}_project_{task.project.id}_tasks',
        {
            'type': message_type,
            'data': {
                'task_id': str(task.id),
                'task_title': task.title,
                'status': task.status,
                'assigned_to': {
                    'id': str(task.assigned_to.id),
                    'email': task.assigned_to.email
                } if task.assigned_to else None,
                'updated_by': {
                    'id': str(task.updated_by.id),
                    'email': task.updated_by.email
                } if task.updated_by else None,
                'timestamp': timezone.now().isoformat()
            }
        }
    )


def broadcast_comment_add(comment, organization):
    """Broadcast new comment to relevant WebSocket connections"""
    channel_layer = get_channel_layer()
    
                                                  
    async_to_sync(channel_layer.group_send)(
        f'org_{organization.slug}_task_{comment.task.id}_comments',
        {
            'type': 'comment_add',
            'data': {
                'comment_id': str(comment.id),
                'task_id': str(comment.task.id),
                'content': comment.content,
                'author': {
                    'id': str(comment.author.id),
                    'email': comment.author.email,
                    'name': f"{comment.author.first_name} {comment.author.last_name}".strip()
                },
                'created_at': comment.created_at.isoformat(),
                'timestamp': timezone.now().isoformat()
            }
        }
    )
    
                                                               
    async_to_sync(channel_layer.group_send)(
        f'org_{organization.slug}_tasks',
        {
            'type': 'comment_add',
            'data': {
                'comment_id': str(comment.id),
                'task_id': str(comment.task.id),
                'task_title': comment.task.title,
                'author': {
                    'id': str(comment.author.id),
                    'email': comment.author.email,
                    'name': f"{comment.author.first_name} {comment.author.last_name}".strip()
                },
                'timestamp': timezone.now().isoformat()
            }
        }
    )


def broadcast_user_presence(user, organization, is_online=True):
    """Broadcast user presence update"""
    channel_layer = get_channel_layer()
    
    message_type = 'user_online' if is_online else 'user_offline'
    
    async_to_sync(channel_layer.group_send)(
        f'org_{organization.slug}_presence',
        {
            'type': message_type,
            'data': {
                'user_id': str(user.id),
                'user_email': user.email,
                'user_name': f"{user.first_name} {user.last_name}".strip(),
                'timestamp': timezone.now().isoformat()
            }
        }
    )
