from django.urls import path
from . import views

app_name = 'billing'

urlpatterns = [
    path('', views.BillingView.as_view(), name='dashboard'),
    path('checkout/<str:price_id>/', views.create_checkout_session, name='create_checkout_session'),
    path('customer-portal/', views.customer_portal, name='customer_portal'),
    path('success/', views.subscription_success, name='success'),

                                                                                         
                                                                                             
                                                                                                     

                   
    path('api/plans/', views.get_available_plans, name='api_plans'),
    path('api/billing/', views.get_current_billing, name='api_billing'),
    path('api/create-checkout-session/', views.create_checkout_session_api, name='api_create_checkout_session'),
    path('api/verify-checkout-session/', views.verify_checkout_session, name='api_verify_checkout_session'),
    path('api/usage-stats/', views.get_usage_stats, name='api_usage_stats'),
]