"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django import views
from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts.views import home_view
                                
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
                        
from api.monitoring_views import prometheus_metrics

urlpatterns = [
                          
    path('metrics/', prometheus_metrics, name='prometheus_metrics'),
    
                                      
    path('health/', include([
        path('', lambda r: __import__('api.health', fromlist=['health_check']).health_check(r)),
        path('ready/', lambda r: __import__('api.health', fromlist=['readiness_check']).readiness_check(r)),
    ])),
    
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('organizations/', include('organizations.urls')),
    path('projects/', include('projects.urls')),
    path('tasks/', include('tasks.urls')),
    path('comments/', include('comments.urls')),

    path('', home_view, name='home'),

              
    path('api/', include('api.urls')),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),

                           
    path('health/', lambda request: JsonResponse({'status': 'ok'}), name='health'),

                                               

                  
    path('billing/', include('billing.urls')),

    path('djstripe/', include('djstripe.urls', namespace='djstripe')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)                  

