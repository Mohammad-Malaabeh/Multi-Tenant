                                                                          
                                                      
from django.urls import reverse_lazy
from django.views.generic import DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from organizations.mixins import OrganizationRequiredMixin
from .models import Comment

class CommentDeleteView(OrganizationRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Comment
    template_name = 'comments/comment_confirm_delete.html'
    context_object_name = 'comment'
    organization_field = 'organization'

    def test_func(self):
                                                                                      
        comment = self.get_object()
        return comment.author == self.request.user or self.request.user.is_superuser or \
               self.request.user.organizationmembership_set.filter(
                   organization=self.request.organization,
                   role__in=['ADMIN', 'OWNER']
               ).exists()

    def handle_no_permission(self):
        messages.error(self.request, "You do not have permission to delete this comment.")
        comment = self.get_object()
        return redirect(reverse_lazy('tasks:detail', kwargs={'project_pk': comment.task.project.pk, 'pk': comment.task.pk}))

    def get_success_url(self):
        messages.success(self.request, "Comment deleted successfully.")
        comment = self.object                                                   
        return reverse_lazy('tasks:detail', kwargs={'project_pk': comment.task.project.pk, 'pk': comment.task.pk})