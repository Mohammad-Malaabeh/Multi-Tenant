from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.conf import settings
from .models import Comment
from tasks.models import Task
from celery import shared_task
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from api.serializers import CommentSerializer

                                                 
@shared_task(bind=True, retry_backoff=True, max_retries=3)
def send_comment_notification_email_task(self, comment_id):
    try:
        comment = Comment.objects.select_related('task__project', 'author').get(id=comment_id)
        task = comment.task
        project = task.project

        recipients = set()
        if task.assigned_to and task.assigned_to != comment.author:
            recipients.add(task.assigned_to.email)
        if project.created_by and project.created_by != comment.author:
            recipients.add(project.created_by.email)
        other_commenters = Comment.objects.filter(task=task).exclude(author=comment.author).values_list('author__email', flat=True).distinct()
        for email in other_commenters:
            recipients.add(email)

        recipients = list(recipients)

        if not recipients:
            return

        mail_subject = f"New comment on task: '{task.title}' in Project '{project.name}'"
        message = render_to_string('comments/emails/new_comment_notification.html', {
            'comment': comment,
            'task': task,
            'project': project,
            'domain': settings.SITE_URL if hasattr(settings, 'SITE_URL') else 'yourdomain.com',
        })

        send_mail(mail_subject, message, settings.DEFAULT_FROM_EMAIL, recipients, fail_silently=False)
        print(f"Sent comment notification for task {task.title} to {', '.join(recipients)}")

    except Comment.DoesNotExist:
        print(f"Comment with ID {comment_id} not found for notification.")
        return
    except Exception as e:
        print(f"Failed to send comment notification for comment {comment_id}: {e}")
        self.retry(exc=e, countdown=30)

@receiver(post_save, sender=Comment)
def comment_created_notification_and_websocket(sender, instance, created, **kwargs):
    if created:
        send_comment_notification_email_task.delay(str(instance.id))

        channel_layer = get_channel_layer()
        org_group_name = f'org_{instance.organization.slug}_tasks'
        project_group_name = f'org_{instance.organization.slug}_project_{instance.task.project.pk}_tasks'

        serializer = CommentSerializer(instance)
        event_data = {
            'type': 'comment_add',
            'data': serializer.data,
            'action': 'created'
        }

        async_to_sync(channel_layer.group_send)(
            org_group_name,
            event_data
        )
        async_to_sync(channel_layer.group_send)(
            project_group_name,
            event_data
        )

@receiver(post_delete, sender=Comment)
def comment_deleted_websocket(sender, instance, **kwargs):
    channel_layer = get_channel_layer()
    org_group_name = f'org_{instance.organization.slug}_tasks'
    project_group_name = f'org_{instance.organization.slug}_project_{instance.task.project.pk}_tasks'

    event_data = {
        'type': 'comment_add',
        'data': {'id': str(instance.id), 'task_id': str(instance.task.id)},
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