def tenant_info(request):
    """
    Adds current subdomain (if any) to the template context.
    """
    domain = request.get_host().split(':')[0]                         
    subdomain_parts = domain.split('.')

                                                                                    
                                                                   
    if len(subdomain_parts) > 2 and subdomain_parts[-2:] == ['localhost']:                 
        main_domain = 'localhost'
    elif len(subdomain_parts) > 2:                                      
        main_domain = ".".join(subdomain_parts[-2:])
    else:                                       
        main_domain = domain

                                                                                                            
                                 
                                                                                         
                                                                       

                                                                          
                                         
                                                                                

    current_subdomain = getattr(request, 'current_subdomain', None)
    base_domain_for_urls = request.get_host()
    if current_subdomain:
        base_domain_for_urls = base_domain_for_urls.replace(f"{current_subdomain}.", "", 1)
        if ':' in base_domain_for_urls:                       
            base_domain_for_urls = base_domain_for_urls.split(':')[0] + ':' + request.get_host().split(':')[1]


    return {
        'request_organization': getattr(request, 'organization', None),
        'request_current_subdomain': current_subdomain,
        'request_base_domain_for_urls': base_domain_for_urls,                               
    }