import django_filters
from projects.models import Project
from tasks.models import Task
from comments.models import Comment
from django.contrib.auth import get_user_model

User = get_user_model()

class ProjectFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr='icontains')
    status = django_filters.ChoiceFilter(choices=Project)                                        
                                                                                 
    status = django_filters.CharFilter(lookup_expr='iexact')                              

    class Meta:
        model = Project
        fields = ['name', 'status']

class TaskFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(lookup_expr='icontains')
    status = django_filters.ChoiceFilter(choices=Task.status.field.choices)
    priority = django_filters.ChoiceFilter(choices=Task.priority.field.choices)
    assigned_to = django_filters.ModelChoiceFilter(queryset=User.objects.all())                                           
    project = django_filters.ModelChoiceFilter(queryset=Project.objects.all())                                           
    due_date_after = django_filters.DateFilter(field_name='due_date', lookup_expr='gte')
    due_date_before = django_filters.DateFilter(field_name='due_date', lookup_expr='lte')

    class Meta:
        model = Task
        fields = ['title', 'status', 'priority', 'assigned_to', 'project', 'due_date']

class CommentFilter(django_filters.FilterSet):
    content = django_filters.CharFilter(lookup_expr='icontains')
    author = django_filters.ModelChoiceFilter(queryset=User.objects.all())                                           
    task = django_filters.ModelChoiceFilter(queryset=Task.objects.all())                                           

    class Meta:
        model = Comment
        fields = ['content', 'author', 'task']