from django.urls import path
from . import views

app_name = 'organizations'

urlpatterns = [
    path('', views.organization_list_view, name='list'),
    path('create/', views.organization_create_view, name='create'),
    path('join/', views.join_organization, name='join'),
    path('<slug:org_slug>/', views.organization_detail_view, name='detail'),
]