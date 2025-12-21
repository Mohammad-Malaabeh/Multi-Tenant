from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages
from django.utils.deprecation import MiddlewareMixin
from organizations.models import OrganizationMembership                                   

class QuotaCheckMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.user.is_authenticated and hasattr(request, 'organization') and request.organization:
            org = request.organization
            billing = org.billing                                    
            if not billing:                                                         
                return None

                                                       
                                                                                    
                                                                              
                                                                                                                                   
                                                                                           

                                                                                 
                                                                                  
                                                                                                  

        return None                      