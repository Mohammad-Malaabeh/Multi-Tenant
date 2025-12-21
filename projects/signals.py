from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Project, ProjectMembership
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from api.serializers import ProjectSerializer
from realtime.models import ActivityLog

def send_project_membership_notification(membership, added_by=None):
    """
    Send email notification when a user is added to a project.
    """
    try:
        from django.core.mail import send_mail
        from django.template.loader import render_to_string
        from django.utils.html import strip_tags
        from django.conf import settings
        
        subject = f"Added to Project: {membership.project.name}"
        template_name = "emails/project_membership_notification.html"
        
        context = {
            "project": membership.project,
            "user": membership.user,
            "membership": membership,
            "added_by": added_by,
            "site_url": getattr(settings, 'SITE_URL', '127.0.0.1:8000'),
        }
        
        html_message = render_to_string(template_name, context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
            recipient_list=[membership.user.email],
            html_message=html_message,
            fail_silently=True,
        )
        return True
    except Exception as e:
        print(f"Failed to send project membership email: {e}")
        return False

@receiver(post_save, sender=ProjectMembership)
def project_membership_created(sender, instance, created, **kwargs):
    """
    Send email notification when a user is added to a project.
    """
    if created:
        send_project_membership_notification(instance, added_by=instance.project.created_by)

@receiver(post_save, sender=Project)
def project_changed(sender, instance, created, **kwargs):
    channel_layer = get_channel_layer()
    group_name = f'org_{instance.organization.slug}_tasks'

    serializer = ProjectSerializer(instance)
    event_data = {
        'type': 'project_update',
        'data': serializer.data,
        'action': 'created' if created else 'updated'
    }

    user = instance.created_by
    if user:
        if created:
            ActivityLog.objects.create(
                user=user,
                organization=instance.organization,
                activity_type='project_create',
                description=f"Project '{instance.name}' was created",
                project=instance
            )
        else:
            ActivityLog.objects.create(
                user=user,
                organization=instance.organization,
                activity_type='project_update',
                description=f"Project '{instance.name}' was updated",
                project=instance
            )

    async_to_sync(channel_layer.group_send)(
        group_name,
        event_data
    )

@receiver(post_delete, sender=Project)
def project_deleted(sender, instance, **kwargs):
    channel_layer = get_channel_layer()
    group_name = f'org_{instance.organization.slug}_tasks'

    user = instance.created_by
    if user:
        ActivityLog.objects.create(
            user=user,
            organization=instance.organization,
            activity_type='project_delete',
            description=f"Project '{instance.name}' was deleted"
        )

    event_data = {
        'type': 'project_update',
        'data': {'id': str(instance.id)},
        'action': 'deleted'
    }

    async_to_sync(channel_layer.group_send)(
        group_name,
        event_data
    )