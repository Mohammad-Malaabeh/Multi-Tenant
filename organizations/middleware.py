import re
from django.conf import settings
from django.http import Http404, HttpResponseForbidden
from django.urls import set_urlconf, reverse
from django.shortcuts import redirect
from django.utils.deprecation import MiddlewareMixin
from django.contrib import messages
from .models import Organization, OrganizationMembership

                            
                                                                              
TENANT_SUBDOMAIN_PREFIX = r'^(?P<subdomain>.+)\.'
TENANT_MAIN_DOMAIN = settings.ALLOWED_HOSTS[0].split('.')[-2:]                                             

class OrganizationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        hostname = request.get_host().lower()
        subdomain_match = re.match(TENANT_SUBDOMAIN_PREFIX, hostname)

        organization = None
        current_subdomain = None

        if subdomain_match:
            subdomain = subdomain_match.group('subdomain')
                                                                                         
            if subdomain == 'www' or subdomain == '':
                                                                                                
                pass
            else:
                try:
                    organization = Organization.objects.get(slug=subdomain)
                    current_subdomain = subdomain
                except Organization.DoesNotExist:
                    pass
        
                                                                                 
                                                                                 
        if not organization:
            org_slug = request.headers.get('X-Organization-Slug')
            if org_slug:
                try:
                    organization = Organization.objects.get(slug=org_slug)
                    current_subdomain = org_slug
                except Organization.DoesNotExist:
                    pass

        request.organization = organization
        request.current_subdomain = current_subdomain

                                                                                 
                                                             
        exempt_paths = [
            reverse('home'), 
            reverse('accounts:login'), 
            reverse('accounts:logout'), 
            reverse('accounts:signup'), 
            reverse('accounts:profile'), 
            reverse('organizations:list'), 
            reverse('organizations:create'), 
            reverse('organizations:join'), 
            reverse('admin:index')
        ]

        if request.user.is_authenticated and organization and request.path not in exempt_paths:
            if not OrganizationMembership.objects.filter(
                organization=organization,
                user=request.user
            ).exists():
                # Check if user is pending approval
                # ... skipping pending check implied by ... logic

                messages.error(request, f"You do not have access to '{organization.name}'.")
                
                request.organization = None
                request.current_subdomain = None
                return redirect(reverse('organizations:list'))
        elif request.user.is_authenticated and not organization and request.path not in exempt_paths and not request.path.startswith('/accounts/activate/'):
                                                                                                    
                                                                                                                  
                                         
                                                                                 
             pass                                                          

                                          
                                                                                        
                                                                                      
                                                                        
        if request.path.startswith('/admin/'):
                                                                                      
                                                                     
            pass

    def process_view(self, request, view_func, view_args, view_kwargs):
                                                                                      
                                                                                 
        pass