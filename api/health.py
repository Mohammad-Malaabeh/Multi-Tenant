from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.db import connection
from django.core.cache import cache
import redis


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check endpoint for monitoring and load balancers.
    Returns 200 if all critical services are healthy.
    """
    health_status = {
        'status': 'healthy',
        'services': {}
    }
    
    overall_healthy = True
    
                    
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        health_status['services']['database'] = 'healthy'
    except Exception as e:
        health_status['services']['database'] = f'unhealthy: {str(e)}'
        overall_healthy = False
    
                       
    try:
        cache.set('health_check', 'ok', 10)
        if cache.get('health_check') == 'ok':
            health_status['services']['cache'] = 'healthy'
        else:
            health_status['services']['cache'] = 'unhealthy: cache read failed'
            overall_healthy = False
    except Exception as e:
        health_status['services']['cache'] = f'unhealthy: {str(e)}'
        overall_healthy = False
    
                                             
    try:
        from config.celery import app
        inspector = app.control.inspect()
        stats = inspector.stats()
        if stats:
            health_status['services']['celery'] = 'healthy'
        else:
            health_status['services']['celery'] = 'no workers available'
                                             
    except Exception as e:
        health_status['services']['celery'] = f'unavailable: {str(e)}'
    
    if not overall_healthy:
        health_status['status'] = 'unhealthy'
        return Response(health_status, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    
    return Response(health_status, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([AllowAny])
def readiness_check(request):
    """
    Readiness check for Kubernetes/container orchestration.
    Returns 200 when the application is ready to serve traffic.
    """
    try:
                                                   
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return Response({'status': 'ready'}, status=status.HTTP_200_OK)
    except Exception as e:
        return Response(
            {'status': 'not ready', 'error': str(e)},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )
