from django.core.cache import cache
from django.http import JsonResponse
from functools import wraps
import time


class TenantRateLimitMiddleware:
    """
    Middleware to enforce API rate limiting per tenant based on their plan.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        
        # Rate limits per plan (requests per hour)
        self.RATE_LIMITS = {
            'free': 100,
            'pro': 1000,
            'enterprise': 10000,
        }
    
    def __call__(self, request):
        # Skip rate limiting for non-API endpoints
        if not request.path.startswith('/api/'):
            return self.get_response(request)
        
        # Skip for unauthenticated requests (they have separate limits)
        if not request.user.is_authenticated:
            return self.get_response(request)
        
        # Get organization from request
        organization = getattr(request, 'organization', None)
        if not organization:
            return self.get_response(request)
        
        # Determine rate limit based on plan
        plan_slug = 'free'
        if hasattr(organization, 'billing') and organization.billing.current_plan:
            plan_slug = organization.billing.current_plan.slug
        
        rate_limit = self.RATE_LIMITS.get(plan_slug, 100)
        
        # Create cache key for this tenant
        cache_key = f'rate_limit:{organization.id}'
        
        # Get current request count
        current_count = cache.get(cache_key, 0)
        
        # Check if limit exceeded
        if current_count >= rate_limit:
            return JsonResponse({
                'error': 'Rate limit exceeded',
                'detail': f'Your {plan_slug} plan allows {rate_limit} requests per hour. Upgrade your plan for higher limits.',
                'retry_after': 3600  # seconds
            }, status=429)
        
        # Increment counter
        if current_count == 0:
            # First request in this window, set with expiry
            cache.set(cache_key, 1, 3600)  # 1 hour
        else:
            # Increment existing counter
            cache.incr(cache_key)
        
        # Add rate limit headers
        response = self.get_response(request)
        response['X-RateLimit-Limit'] = str(rate_limit)
        response['X-RateLimit-Remaining'] = str(max(0, rate_limit - current_count - 1))
        response['X-RateLimit-Reset'] = str(int(time.time()) + 3600)
        
        return response


def rate_limit_per_tenant(limit=None):
    """
    Decorator to apply rate limiting to specific views.
    Usage: @rate_limit_per_tenant(limit=100)
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return JsonResponse({'error': 'Authentication required'}, status=401)
            
            organization = getattr(request, 'organization', None)
            if not organization:
                return JsonResponse({'error': 'No organization selected'}, status=400)
            
            # Use custom limit or default to plan limit
            if limit:
                rate_limit = limit
            else:
                plan_slug = 'free'
                if hasattr(organization, 'billing') and organization.billing.current_plan:
                    plan_slug = organization.billing.current_plan.slug
                
                limits = {'free': 100, 'pro': 1000, 'enterprise': 10000}
                rate_limit = limits.get(plan_slug, 100)
            
            cache_key = f'rate_limit:{organization.id}:{view_func.__name__}'
            current_count = cache.get(cache_key, 0)
            
            if current_count >= rate_limit:
                return JsonResponse({
                    'error': 'Rate limit exceeded for this endpoint',
                    'retry_after': 3600
                }, status=429)
            
            if current_count == 0:
                cache.set(cache_key, 1, 3600)
            else:
                cache.incr(cache_key)
            
            return view_func(request, *args, **kwargs)
        
        return wrapped_view
    return decorator
