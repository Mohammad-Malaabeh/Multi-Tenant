from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

                                                     

@login_required
def organization_list_view(request):
    """Redirect to Angular frontend organizations page"""
    return redirect('http://localhost:4200/organizations')

@login_required
def organization_create_view(request):
    """Redirect to Angular frontend organization create page"""
    return redirect('http://localhost:4200/organizations')

@login_required
def organization_detail_view(request, org_slug):
    """Redirect to Angular frontend organization detail page"""
    return redirect(f'http://localhost:4200/organizations/{org_slug}')

@login_required
def join_organization(request):
    """Redirect to Angular frontend"""
    return redirect('http://localhost:4200/organizations')