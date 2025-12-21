"""
Monitoring views for Prometheus metrics and health checks.
"""
from django.http import HttpResponse
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count
from api.metrics import (
    organization_total, active_users, project_total,
    task_total, subscription_total
)


@csrf_exempt
def prometheus_metrics(request):
    """
    Expose Prometheus metrics endpoint.
    """
                                            
    update_business_metrics()
    
    metrics = generate_latest()
    return HttpResponse(metrics, content_type=CONTENT_TYPE_LATEST)


def update_business_metrics():
    """Update all business metrics gauges."""
    from organizations.models import Organization
    from accounts.models import User
    from projects.models import Project
    from tasks.models import Task
    from djstripe.models import Subscription
    
                          
    org_count = Organization.objects.count()
    organization_total.set(org_count)
    
                  
    active_user_count = User.objects.filter(is_active=True).count()
    active_users.set(active_user_count)
    
                            
    task_statuses = Task.objects.values('status').annotate(count=Count('id'))
    for status_data in task_statuses:
        task_total.labels(status=status_data['status']).set(status_data['count'])
    
                          
    try:
        active_subs = Subscription.objects.filter(status='active').values('plan__product__name').annotate(count=Count('id'))
        for sub_data in active_subs:
            plan_name = sub_data['plan__product__name'] or 'unknown'
            subscription_total.labels(plan=plan_name).set(sub_data['count'])
    except Exception:
                                             
        pass
