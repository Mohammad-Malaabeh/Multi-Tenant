from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from organizations.mixins import OrganizationRequiredMixin
from projects.models import Project
from comments.forms import CommentForm
from .models import Task
from .forms import TaskForm

class TaskPermissionsMixin(OrganizationRequiredMixin, UserPassesTestMixin):
    """
    Base mixin for task-related views to ensure user is a member of the task's organization.
    And to ensure the task belongs to the active organization.
    """
    model = Task
    organization_field = 'organization'

    def test_func(self):
                                                                                                       
                                                                                   
                                                           
        if self.kwargs.get('pk'):
            task = get_object_or_404(self.model, pk=self.kwargs['pk'])
            return task.organization == self.request.organization
        return True                                                                               

    def handle_no_permission(self):
        messages.error(self.request, "You do not have permission to access this task or it does not exist in your current organization.")
                                                                                                        
                                                                                      
        if self.kwargs.get('project_pk'):
            return redirect(reverse_lazy('projects:detail', kwargs={'pk': self.kwargs['project_pk']}))
        return redirect(reverse_lazy('projects:list'))

class TaskCreateView(TaskPermissionsMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    organization_field = 'organization'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['organization'] = self.request.organization                                                   
        return kwargs

    def form_valid(self, form):
        project_pk = self.kwargs.get('project_pk')
        project = get_object_or_404(Project, pk=project_pk, organization=self.request.organization)
        form.instance.project = project
        form.instance.organization = self.request.organization
        form.instance.created_by = self.request.user
        messages.success(self.request, f"Task '{form.instance.title}' created successfully in project '{project.name}'.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('tasks:detail', kwargs={'project_pk': self.kwargs.get('project_pk'), 'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['action'] = 'Create'
        project_pk = self.kwargs.get('project_pk')
        if project_pk:
            context['project'] = get_object_or_404(Project, pk=project_pk, organization=self.request.organization)
        return context

class TaskListView(TaskPermissionsMixin, ListView):
    model = Task
    template_name = 'tasks/task_list.html'
    context_object_name = 'tasks'
    organization_field = 'organization'
    paginate_by = 10                          

    def get_queryset(self):
        queryset = super().get_queryset()
        project_pk = self.kwargs.get('project_pk')
        if project_pk:
            project = get_object_or_404(Project, pk=project_pk, organization=self.request.organization)
            queryset = queryset.filter(project=project)
                                                                                         
        return queryset.select_related('project', 'assigned_to', 'created_by')

class TaskDetailView(TaskPermissionsMixin, DetailView):
    model = Task
    template_name = 'tasks/task_detail.html'
    context_object_name = 'task'
    organization_field = 'organization'

    def get_queryset(self):
        queryset = super().get_queryset()
                                                                 
        return queryset.select_related('project__organization', 'assigned_to', 'created_by').prefetch_related(
            models.Prefetch('comments', queryset=Comment.objects.select_related('author').order_by('created_at'))
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
                                                     
        context['comments'] = self.object.comments.all()
        return context

@login_required
def add_comment_to_task(request, project_pk, pk):
    task = get_object_or_404(Task, pk=pk, project__organization=request.organization, organization=request.organization)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.organization = request.organization
            comment.save()
            messages.success(request, 'Comment added successfully!')
        else:
            messages.error(request, 'Error adding comment.')
    return redirect(reverse_lazy('tasks:detail', kwargs={'project_pk': project_pk, 'pk': pk}))


class TaskUpdateView(TaskPermissionsMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    context_object_name = 'task'
    organization_field = 'organization'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['organization'] = self.request.organization
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, f"Task '{form.instance.title}' updated successfully!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('tasks:detail', kwargs={'project_pk': self.object.project.pk, 'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['action'] = 'Update'
        return context

class TaskDeleteView(TaskPermissionsMixin, DeleteView):
    model = Task
    template_name = 'tasks/task_confirm_delete.html'
    context_object_name = 'task'
    organization_field = 'organization'

    def form_valid(self, form):
        messages.success(self.request, f"Task '{self.object.title}' soft-deleted successfully!")
        self.object.delete()                               
        return HttpResponseRedirect(self.get_success_url())                                    

    def get_success_url(self):
        return reverse_lazy('projects:detail', kwargs={'pk': self.object.project.pk})