from django.db import models
from django.conf import settings
import uuid
from organizations.mixins import OrganizationManager                            
from organizations.models import Organization
from simple_history.models import HistoricalRecords
from django.core.validators import MaxLengthValidator

class Project(models.Model):
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Completed', 'Completed'),
        ('Archived', 'Archived'),
        ('On Hold', 'On Hold'),                             
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, validators=[MaxLengthValidator(1500)])
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Active')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_projects')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    history = HistoricalRecords()

    objects = OrganizationManager()                         

    class Meta:
        unique_together = ('organization', 'name')                                                       
        ordering = ['name']
        indexes = [
            models.Index(fields=['organization', 'status']),
            models.Index(fields=['organization', 'created_at']),
        ]

    def __str__(self):
        return f"{self.name} ({self.organization.name})"

class ProjectMembership(models.Model):
                                                                                          
                                                                                 
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('project', 'user')
        verbose_name = 'project membership'
        verbose_name_plural = 'project memberships'

    def __str__(self):
        return f"{self.user.email} is member of {self.project.name}"