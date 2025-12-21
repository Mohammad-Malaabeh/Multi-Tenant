from django.contrib import admin
from .models import Project

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'organization', 'status', 'created_by', 'created_at')
    list_filter = ('organization', 'status', 'created_at')
    search_fields = ('name', 'description')
    raw_id_fields = ('created_by', 'organization')                                                                                                      

