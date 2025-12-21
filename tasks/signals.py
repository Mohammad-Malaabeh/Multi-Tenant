from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Task
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from api.serializers import TaskSerializer
from realtime.models import ActivityLog

def send_task_assignment_notification(task):
    """
    Send email notification when a task is assigned to a user.
    """
    try:
        from django.core.mail import send_mail
        from django.template.loader import render_to_string
        from django.utils.html import strip_tags
        from django.conf import settings
        
        if not task.assigned_to:
            return False
        
        subject = f"New Task Assigned: {task.title}"
        template_name = "emails/task_assigned_notification.html"
        
        context = {
            "task": task,
            "user": task.assigned_to,
            "site_url": getattr(settings, 'SITE_URL', '127.0.0.1:8000'),
        }
        
        html_message = render_to_string(template_name, context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
            recipient_list=[task.assigned_to.email],
            html_message=html_message,
            fail_silently=True,
        )
        return True
    except Exception as e:
        print(f"Failed to send task assignment email: {e}")
        return False

@receiver(post_save, sender=Task)
def task_changed(sender, instance, created, **kwargs):
    channel_layer = get_channel_layer()
    
    org_group_name = f'org_{instance.organization.slug}_tasks'
    
    project_group_name = f'org_{instance.organization.slug}_project_{instance.project.pk}_tasks'

    serializer = TaskSerializer(instance)
    event_data = {
        'type': 'task_update',
        'data': serializer.data,
        'action': 'created' if created else 'updated'
    }

    async_to_sync(channel_layer.group_send)(
        org_group_name,
        event_data
    )
    async_to_sync(channel_layer.group_send)(
        project_group_name,
        event_data
    )

    user = instance.created_by
    if created:
        if user:
            ActivityLog.objects.create(
                user=user,
                organization=instance.organization,
                activity_type='task_create',
                description=f"Task '{instance.title}' was created",
                task=instance
            )
        # Send email notification if task is assigned
        if instance.assigned_to:
            send_task_assignment_notification(instance)
    elif instance.is_deleted:
        if user:
            ActivityLog.objects.create(
                user=user,
                organization=instance.organization,
                activity_type='task_delete',
                description=f"Task '{instance.title}' was deleted",
                task=instance
            )
    else:
        # Check if task was assigned to someone (update case)
        if instance.assigned_to:
            # Get the previous state to check if assignment changed
            try:
                old_task = Task.objects.get(id=instance.id)
                if old_task.assigned_to != instance.assigned_to:
                    send_task_assignment_notification(instance)
            except Task.DoesNotExist:
                # If we can't find the old task, send notification anyway
                send_task_assignment_notification(instance)

@receiver(post_delete, sender=Task)
def task_deleted(sender, instance, **kwargs):
    channel_layer = get_channel_layer()
    org_group_name = f'org_{instance.organization.slug}_tasks'
    project_group_name = f'org_{instance.organization.slug}_project_{instance.project.pk}_tasks'

    event_data = {
        'type': 'task_update',
        'data': {'id': str(instance.id)},
        'action': 'deleted'
    }

    async_to_sync(channel_layer.group_send)(
        org_group_name,
        event_data
    )
    async_to_sync(channel_layer.group_send)(
        project_group_name,
        event_data
    )

    # For hard deletes
    user = instance.created_by
    if user:
        ActivityLog.objects.create(
            user=user,
            organization=instance.organization,
            activity_type='task_delete',
            description=f"Task '{instance.title}' was permanently deleted",
        )