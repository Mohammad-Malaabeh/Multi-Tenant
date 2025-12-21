import os
from django.db import models
from django.conf import settings
import uuid
from simple_history.models import HistoricalRecords
                                                                      
                                               
                                                                                            
from organizations.mixins import OrganizationManager
from tasks.models import Task
from PIL import Image
from io import BytesIO
from django.core.files.base import ContentFile
import mimetypes

class Comment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='comments')
    organization = models.ForeignKey('organizations.Organization', on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    history = HistoricalRecords()

    objects = OrganizationManager()

    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['task', 'created_at']),
            models.Index(fields=['organization', 'created_at']),
        ]

    def __str__(self):
        return f"Comment by {self.author.email} on {self.task.title}"

    def save(self, *args, **kwargs):
        if self.task and not self.organization:
            self.organization = self.task.organization
        elif self.task and self.organization != self.task.organization:                             
            raise ValueError("Comment's organization must match its Task's organization.")
        super().save(*args, **kwargs)

class Attachment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='attachments', null=True, blank=True)
    comment = models.ForeignKey('Comment', on_delete=models.CASCADE, related_name='attachments', null=True, blank=True)
    organization = models.ForeignKey('organizations.Organization', on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(
        upload_to='attachments/%Y/%m/%d/',
        storage=settings.PRIVATE_FILE_STORAGE,
        verbose_name="File"
    )
    file_name = models.CharField(max_length=255, blank=True)
    file_type = models.CharField(max_length=100, blank=True)
    file_size = models.PositiveIntegerField(null=True, blank=True)
    thumbnail = models.ImageField(upload_to='thumbnails/%Y/%m/%d/', blank=True, null=True, storage=settings.PRIVATE_FILE_STORAGE)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='uploaded_attachments')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    objects = OrganizationManager()

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.file_name or self.file.name

    def save(self, *args, **kwargs):
        if not self.file_name:
            self.file_name = self.file.name
        if not self.file_size:
            self.file_size = self.file.size
        if not self.file_type:
            mime_type, _ = mimetypes.guess_type(self.file.name)
            self.file_type = mime_type or 'application/octet-stream'

        if self.file_type and self.file_type.startswith('image/'):
            self._create_thumbnail()

        if self.task and not self.organization:
            self.organization = self.task.organization
        elif self.comment and not self.organization:
            self.organization = self.comment.organization
        elif not self.organization and self.uploaded_by and hasattr(self.uploaded_by, 'organizationmembership_set'):
            primary_membership = self.uploaded_by.organizationmembership_set.first()
            if primary_membership:
                self.organization = primary_membership.organization

        super().save(*args, **kwargs)

    def _create_thumbnail(self):
        if not self.file:
            return

        if not self.file.name.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp')):
            return

        img = Image.open(self.file)
        img.thumbnail((128, 128))

        thumb_name, thumb_extension = os.path.splitext(self.file.name)
        thumb_extension = thumb_extension.lower()

        thumb_filename = thumb_name + '_thumb' + thumb_extension

        temp_thumb = BytesIO()
        if thumb_extension in ['.jpg', '.jpeg']:
            img.save(temp_thumb, format='JPEG', quality=90)
        elif thumb_extension == '.png':
            img.save(temp_thumb, format='PNG')
        elif thumb_extension == '.gif':
            img.save(temp_thumb, format='GIF')
        else:
            img.save(temp_thumb, format='JPEG', quality=90)

        temp_thumb.seek(0)
        self.thumbnail.save(thumb_filename, ContentFile(temp_thumb.read()), save=False)
        temp_thumb.close()

    @property
    def is_image(self):
        return self.file_type and self.file_type.startswith('image/')

    def get_signed_url(self, expiration=3600):
        if self.file:
            return self.file.storage.url(self.file.name)
        return None

    def get_thumbnail_url(self, expiration=3600):
        if self.thumbnail:
            return self.thumbnail.storage.url(self.thumbnail.name)
        return None
