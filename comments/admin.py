from django.contrib import admin
from .models import Comment, Attachment                    

class AttachmentInline(admin.TabularInline):
    model = Attachment
    extra = 1                                   
    fields = ('file', 'file_name', 'uploaded_by', 'uploaded_at', 'thumbnail')
    readonly_fields = ('uploaded_by', 'uploaded_at', 'thumbnail')                                           
                                                       
    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        formset.form.base_fields['uploaded_by'].initial = request.user.id                        
        return formset

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('task', 'author', 'created_at', 'content_snippet')
    list_filter = ('task__project__organization', 'created_at', 'author')
    search_fields = ('content', 'author__email', 'task__title')
    raw_id_fields = ('task', 'author')
    inlines = [AttachmentInline]                         

    def content_snippet(self, obj):
        return obj.content[:75] + '...' if len(obj.content) > 75 else obj.content
    content_snippet.short_description = 'Content'

@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'task', 'comment', 'organization', 'uploaded_by', 'uploaded_at', 'file_type', 'file_size')
    list_filter = ('organization', 'file_type', 'uploaded_at')
    search_fields = ('file_name', 'uploaded_by__email', 'task__title', 'comment__content')
    readonly_fields = ('file_type', 'file_size', 'uploaded_at', 'thumbnail_preview')

    def thumbnail_preview(self, obj):
        if obj.thumbnail:
                                                                                   
                                                                   
            return mark_safe(f'<img src="{obj.get_thumbnail_url()}" width="100" height="100" style="object-fit: cover;" />')
        return "No Thumbnail"
    thumbnail_preview.short_description = 'Thumbnail'
    from django.utils.safestring import mark_safe                       