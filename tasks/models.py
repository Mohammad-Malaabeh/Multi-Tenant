from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid
from organizations.mixins import OrganizationManager
from projects.models import Project
from simple_history.models import HistoricalRecords               

class SoftDeleteQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

class SoftDeleteManager(OrganizationManager):                                         
    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).filter(is_deleted=False)

    def all_with_deleted(self):
        return SoftDeleteQuerySet(self.model, using=self._db)

    def active(self):
        return self.get_queryset().active()

    def deleted(self):
        return self.get_queryset().deleted()

class Task(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    organization = models.ForeignKey('organizations.Organization', on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=50,
        choices=[
            ('Open', 'Open'),
            ('In Progress', 'In Progress'),
            ('Review', 'Review'),
            ('Closed', 'Closed'),
        ],
        default='Open'
    )
    priority = models.CharField(
        max_length=50,
        choices=[
            ('Low', 'Low'),
            ('Medium', 'Medium'),
            ('High', 'High'),
        ],
        default='Medium'
    )
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tasks')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_tasks')
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='updated_tasks')
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)                 
    deleted_at = models.DateTimeField(null=True, blank=True)                 

    objects = SoftDeleteManager()                              
    history = HistoricalRecords()               

    class Meta:
        ordering = ['due_date', 'priority', 'created_at']
        indexes = [
            models.Index(fields=['project', 'status']),
            models.Index(fields=['project', 'assigned_to']),
            models.Index(fields=['organization', 'status']),
            models.Index(fields=['is_deleted', 'organization']),                        
        ]

    def __str__(self):
        return f"{self.title} (Project: {self.project.name})"

    def delete(self, *args, **kwargs):
        """Perform a soft delete instead of hard delete."""
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()
                                                          
                                                                      

    def restore(self, *args, **kwargs):
        """Restore a soft-deleted task."""
        self.is_deleted = False
        self.deleted_at = None
        self.save()

    def save(self, *args, **kwargs):
        if self.project and not self.organization:
            self.organization = self.project.organization
        elif self.project and self.organization != self.project.organization:                             
            raise ValueError("Task's organization must match its Project's organization.")
        super().save(*args, **kwargs)