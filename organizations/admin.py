from django.contrib import admin
from .models import Organization, OrganizationMembership

class OrganizationMembershipInline(admin.TabularInline):
    model = OrganizationMembership
    extra = 1                                   

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'owner', 'created_at')
    search_fields = ('name', 'slug', 'owner__email')
    list_filter = ('created_at',)
    inlines = [OrganizationMembershipInline]
    prepopulated_fields = {'slug': ('name',)}

@admin.register(OrganizationMembership)
class OrganizationMembershipAdmin(admin.ModelAdmin):
    list_display = ('organization', 'user', 'role', 'joined_at')
    search_fields = ('organization__name', 'user__email')
    list_filter = ('role', 'organization__name')