import django_filters
from .models import Project

class ProjectFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr='icontains', label='Project Name Contains')
    status = django_filters.ChoiceFilter(choices=[('Active', 'Active'), ('Completed', 'Completed'), ('Archived', 'Archived')], empty_label="Any Status")

    class Meta:
        model = Project
        fields = ['name', 'status']