from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from projects.models import Project
from tasks.models import Task
from .models import ActivityLog

@receiver(post_save, sender=Project)
def log_project_activity(sender, instance, created, **kwargs):
    user = instance.created_by
    if not user:
        return

    if created:
        ActivityLog.objects.create(
            organization=instance.organization,
            user=user,
            project=instance,
            activity_type='project_create',
            description=f"New Project '{instance.name}' created by {user.email}"
        )
    else:
        ActivityLog.objects.create(
            organization=instance.organization,
            user=user,
            project=instance,
            activity_type='project_update',
            description=f"Project '{instance.name}' updated by {user.email}"
        )

@receiver(post_delete, sender=Project)
def log_project_deletion(sender, instance, **kwargs):
    user = instance.created_by
    if not user:
        return

    ActivityLog.objects.create(
        organization=instance.organization,
        user=user,
        project=None,  # Project is deleted
        activity_type='project_delete',
        description=f"Project '{instance.name}' deleted by {user.email}"
    )

@receiver(post_save, sender=Task)
def log_task_activity(sender, instance, created, **kwargs):
    user = instance.created_by
    if not user:
        return

    if instance.is_deleted:
        # Soft delete handling
        ActivityLog.objects.create(
            organization=instance.organization,
            user=user,
            project=instance.project,
            task=instance,
            activity_type='task_delete',
            description=f"Task '{instance.title}' deleted"
        )
    elif created:
        ActivityLog.objects.create(
            organization=instance.organization,
            user=user,
            project=instance.project,
            task=instance,
            activity_type='task_create',
            description=f"New Task '{instance.title}' created"
        )
    
@receiver(post_delete, sender=Task)
def log_task_deletion(sender, instance, **kwargs):
    user = instance.created_by
    if not user:
        return

    ActivityLog.objects.create(
        organization=instance.organization,
        user=user,
        project=instance.project,
        task=None, # Task is deleted
        activity_type='task_delete',
        description=f"Task '{instance.title}' deleted"
    )
