from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import OnlineUser, TypingIndicator, Notification, ActivityLog


@admin.register(OnlineUser)
class OnlineUserAdmin(admin.ModelAdmin):
    """Admin configuration for OnlineUser model"""
    list_display = [
        'user_email', 'organization_name', 'is_online', 
        'last_seen', 'channel_name_truncated'
    ]
    list_filter = ['is_online', 'organization', 'last_seen']
    search_fields = ['user__email', 'organization__name', 'channel_name']
    readonly_fields = ['id', 'last_seen']
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User Email'
    user_email.admin_order_field = 'user__email'
    
    def organization_name(self, obj):
        return obj.organization.name
    organization_name.short_description = 'Organization'
    organization_name.admin_order_field = 'organization__name'
    
    def channel_name_truncated(self, obj):
        if len(obj.channel_name) > 30:
            return obj.channel_name[:30] + '...'
        return obj.channel_name
    channel_name_truncated.short_description = 'Channel Name'
    
    actions = ['mark_offline', 'cleanup_old_users']
    
    def mark_offline(self, request, queryset):
        updated = queryset.update(is_online=False)
        self.message_user(request, f'{updated} users marked as offline.')
    mark_offline.short_description = 'Mark selected users as offline'
    
    def cleanup_old_users(self, request, queryset):
        from django.utils import timezone
        from datetime import timedelta
        cutoff = timezone.now() - timedelta(hours=1)
        old_users = queryset.filter(last_seen__lt=cutoff)
        count = old_users.count()
        old_users.delete()
        self.message_user(request, f'Cleaned up {count} old online users.')
    cleanup_old_users.short_description = 'Clean up old users (inactive > 1 hour)'


@admin.register(TypingIndicator)
class TypingIndicatorAdmin(admin.ModelAdmin):
    """Admin configuration for TypingIndicator model"""
    list_display = [
        'user_email', 'organization_name', 'target_info', 
        'is_typing', 'started_at', 'updated_at'
    ]
    list_filter = ['is_typing', 'organization', 'updated_at']
    search_fields = ['user__email', 'organization__name']
    readonly_fields = ['id', 'started_at', 'updated_at']
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User Email'
    user_email.admin_order_field = 'user__email'
    
    def organization_name(self, obj):
        return obj.organization.name
    organization_name.short_description = 'Organization'
    organization_name.admin_order_field = 'organization__name'
    
    def target_info(self, obj):
        if obj.task:
            return format_html(
                '<span title="Task">📝 {}</span>',
                obj.task.title[:30] + '...' if len(obj.task.title) > 30 else obj.task.title
            )
        elif obj.project:
            return format_html(
                '<span title="Project">🏗️ {}</span>',
                obj.project.name[:30] + '...' if len(obj.project.name) > 30 else obj.project.name
            )
        return '-'
    target_info.short_description = 'Target'
    
    actions = ['clear_typing_indicators']
    
    def clear_typing_indicators(self, request, queryset):
        updated = queryset.update(is_typing=False)
        self.message_user(request, f'{updated} typing indicators cleared.')
    clear_typing_indicators.short_description = 'Clear selected typing indicators'


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Admin configuration for Notification model"""
    list_display = [
        'title', 'user_email', 'organization_name', 'notification_type',
        'is_read', 'created_at'
    ]
    list_filter = ['notification_type', 'is_read', 'organization', 'created_at']
    search_fields = ['title', 'message', 'user__email', 'organization__name']
    readonly_fields = ['id', 'created_at']
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User Email'
    user_email.admin_order_field = 'user__email'
    
    def organization_name(self, obj):
        return obj.organization.name
    organization_name.short_description = 'Organization'
    organization_name.admin_order_field = 'organization__name'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'organization', 'notification_type', 'title', 'message')
        }),
        ('Related Objects', {
            'fields': ('task', 'project'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_read', 'read_at')
        }),
        ('Metadata', {
            'fields': ('metadata', 'created_at'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['mark_as_read', 'mark_as_unread', 'delete_read_notifications']
    
    def mark_as_read(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(is_read=False).update(
            is_read=True, 
            read_at=timezone.now()
        )
        self.message_user(request, f'{updated} notifications marked as read.')
    mark_as_read.short_description = 'Mark selected as read'
    
    def mark_as_unread(self, request, queryset):
        updated = queryset.filter(is_read=True).update(
            is_read=False, 
            read_at=None
        )
        self.message_user(request, f'{updated} notifications marked as unread.')
    mark_as_unread.short_description = 'Mark selected as unread'
    
    def delete_read_notifications(self, request, queryset):
        count = queryset.filter(is_read=True).count()
        queryset.filter(is_read=True).delete()
        self.message_user(request, f'Deleted {count} read notifications.')
    delete_read_notifications.short_description = 'Delete read notifications'


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    """Admin configuration for ActivityLog model"""
    list_display = [
        'activity_type_display', 'user_email', 'organization_name',
        'description_truncated', 'created_at'
    ]
    list_filter = ['activity_type', 'organization', 'created_at']
    search_fields = ['description', 'user__email', 'organization__name']
    readonly_fields = ['id', 'created_at']
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User Email'
    user_email.admin_order_field = 'user__email'
    
    def organization_name(self, obj):
        return obj.organization.name
    organization_name.short_description = 'Organization'
    organization_name.admin_order_field = 'organization__name'
    
    def activity_type_display(self, obj):
        color_map = {
            'task_create': 'green',
            'task_update': 'blue', 
            'task_delete': 'red',
            'comment_add': 'purple',
            'project_create': 'orange',
            'user_login': 'teal',
            'user_logout': 'gray'
        }
        color = color_map.get(obj.activity_type, 'black')
        return format_html(
            '<span style="color: {};">{}</span>',
            color,
            obj.get_activity_type_display()
        )
    activity_type_display.short_description = 'Activity Type'
    activity_type_display.admin_order_field = 'activity_type'
    
    def description_truncated(self, obj):
        if len(obj.description) > 50:
            return obj.description[:50] + '...'
        return obj.description
    description_truncated.short_description = 'Description'
    
    fieldsets = (
        ('Activity Information', {
            'fields': ('user', 'organization', 'activity_type', 'description')
        }),
        ('Related Objects', {
            'fields': ('task', 'project'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('metadata', 'ip_address', 'user_agent', 'created_at'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['cleanup_old_logs']
    
    def cleanup_old_logs(self, request, queryset):
        from django.utils import timezone
        from datetime import timedelta
        cutoff = timezone.now() - timedelta(days=30)
        old_logs = queryset.filter(created_at__lt=cutoff)
        count = old_logs.count()
        old_logs.delete()
        self.message_user(request, f'Deleted {count} old activity logs (older than 30 days).')
    cleanup_old_logs.short_description = 'Clean up old logs (older than 30 days)'


                                 
class RealtimeAdminSite(admin.AdminSite):
    """Custom admin site for real-time features"""
    site_header = 'Real-Time Features Administration'
    site_title = 'Real-Time Admin'
    index_title = 'Welcome to Real-Time Features Administration'
    
    def get_app_list(self, request):
        """
        Return a sorted list of all the installed apps that have been
        registered in this site.
        """
        app_dict = self._build_app_dict(request)
        
                                   
        app_order = ['Real-time', 'Authentication and Authorization', 'Projects and Tasks']
        sorted_app_list = []
        
        for app_name in app_order:
            for app in app_dict.values():
                if app['name'] == app_name:
                    sorted_app_list.append(app)
                    break
        
                            
        for app in app_dict.values():
            if app not in sorted_app_list:
                sorted_app_list.append(app)
        
        return sorted_app_list


                                   
realtime_admin_site = RealtimeAdminSite(name='realtime_admin')

                                        
realtime_admin_site.register(OnlineUser, OnlineUserAdmin)
realtime_admin_site.register(TypingIndicator, TypingIndicatorAdmin)
realtime_admin_site.register(Notification, NotificationAdmin)
realtime_admin_site.register(ActivityLog, ActivityLogAdmin)
