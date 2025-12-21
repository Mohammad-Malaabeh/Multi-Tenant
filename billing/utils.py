from organizations.models import Organization

def get_subscriber_from_request(request):
    """
    Returns the Organization associated with the current request.
    Assumes `request.organization` is set by the multitenancy middleware.
    """
    return getattr(request, 'organization', None)