                
from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'project', 'organization', 'status', 'priority', 'assigned_to', 'due_date', 'is_deleted', 'deleted_at', 'created_at')
    list_filter = ('organization', 'project', 'status', 'priority', 'assigned_to', 'is_deleted', 'due_date')
    search_fields = ('title', 'description')
    raw_id_fields = ('project', 'assigned_to', 'created_by')

    actions = ['soft_delete_tasks', 'restore_tasks']

    def get_queryset(self, request):
                                                                                             
                                                                           
        return self.model.objects.all_with_deleted()

    def soft_delete_tasks(self, request, queryset):
        queryset.update(is_deleted=True, deleted_at=timezone.now())
        self.message_user(request, f"{queryset.count()} tasks soft-deleted.")
    soft_delete_tasks.short_description = "Soft-delete selected tasks"

    def restore_tasks(self, request, queryset):
        queryset.update(is_deleted=False, deleted_at=None)
        self.message_user(request, f"{queryset.count()} tasks restored.")
    restore_tasks.short_description = "Restore selected tasks"