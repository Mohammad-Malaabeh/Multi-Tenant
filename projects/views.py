from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

                                                

@login_required
def project_list_view(request):
    """Redirect to Angular frontend projects page"""
    return redirect('http://localhost:4200/projects')

@login_required
def project_detail_view(request, pk):
    """Redirect to Angular frontend project detail page"""
    return redirect(f'http://localhost:4200/projects/{pk}')

@login_required
def project_create_view(request):
    """Redirect to Angular frontend"""
    return redirect('http://localhost:4200/projects')

@login_required
def project_update_view(request, pk):
    """Redirect to Angular frontend"""
    return redirect(f'http://localhost:4200/projects/{pk}')

@login_required
def project_delete_view(request, pk):
    """Redirect to Angular frontend"""
    return redirect(f'http://localhost:4200/projects/{pk}')