from django.utils.hashlib import md5

def tenant_key_maker(key, key_prefix, version):
    """
    Generate a cache key that includes the organization slug from the request.
    This ensures that cache entries are specific to each tenant.
    """
    request = None
                                                                        
                                                                         
                                                                                                           
    from organizations.middleware import OrganizationMiddleware
    if hasattr(OrganizationMiddleware, 'request'):                                                      
         request = OrganizationMiddleware.request                                                           

                                                                       
                                                                                         

                                                                                   
                                               
                                                                                   

    organization_slug = getattr(request, 'organization', None) and request.organization.slug or 'no_org'
    cache_key = f"{key_prefix}:{organization_slug}:{version}:{key}"
    return md5(cache_key.encode('utf-8')).hexdigest()