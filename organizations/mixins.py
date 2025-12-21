from django.db import models
from django.http import Http404, HttpResponseForbidden
from django.shortcuts import get_object_or_404
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse

class OrganizationQuerySet(models.QuerySet):
    """
    A custom QuerySet manager that automatically filters by the current organization
    if it's available in the request.
    """
    def for_organization(self, organization):
        return self.filter(organization=organization)

class OrganizationManager(models.Manager):
    """
    Custom manager that returns OrganizationQuerySet.
    """
    def get_queryset(self):
        return OrganizationQuerySet(self.model, using=self._db)

    def for_organization(self, organization):
        return self.get_queryset().for_organization(organization)

class OrganizationRequiredMixin:
    """
    Mixin to ensure an organization is selected (via subdomain) and the user
    is a member of it for class-based views.
    Filters the queryset to only show objects for the current organization.
    """
    organization_field = 'organization'                                                         

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(reverse('accounts:login'))                           

        if not request.organization:
                                                                              
                                                                       
            messages.error(request, "Please select an organization or use an organization-specific URL.")
            return redirect(reverse('organizations:list'))                              

                                                                          
                                                                    
                                                                                   
        from organizations.models import OrganizationMembership
        if not OrganizationMembership.objects.filter(
            organization=request.organization,
            user=request.user
        ).exists():
            messages.error(request, f"You do not have access to the organization '{request.organization.name}'.")
            return redirect(reverse('organizations:list'))                                      

        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
                                                              
        queryset = super().get_queryset()
        organization = self.request.organization
        if organization:
                                                                                    
            filter_kwargs = {self.organization_field: organization}
            return queryset.filter(**filter_kwargs)
        return queryset.none()                                            