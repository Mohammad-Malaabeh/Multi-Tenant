from django.urls import path, include, re_path
from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView,
)
from rest_framework.routers import DefaultRouter
from .views import ProjectViewSet, TaskViewSet, CommentViewSet, AttachmentViewSet, OrganizationViewSet, OrganizationJoinRequestViewSet, NotificationViewSet
from .auth_views import RegisterView, CurrentUserView, CustomTokenObtainPairView, ChangePasswordView, DeleteAccountView, ChangeEmailView, OrganizationMembersView
from .versioning import APIVersionInfoView

router = DefaultRouter()
router.register(r'organizations', OrganizationViewSet)
router.register(r'projects', ProjectViewSet)
router.register(r'tasks', TaskViewSet)
router.register(r'comments', CommentViewSet)
router.register(r'attachments', AttachmentViewSet)
router.register(r'join-requests', OrganizationJoinRequestViewSet, basename='join-request')
router.register(r'notifications', NotificationViewSet, basename='notification')

app_name = 'api'

urlpatterns = [
                             
    path('version/', APIVersionInfoView.as_view(), name='api_version_info'),
    
                                  
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/user/', CurrentUserView.as_view(), name='current_user'),
    path('auth/change-password/', ChangePasswordView.as_view(), name='change_password'),
    path('auth/change-email/', ChangeEmailView.as_view(), name='change_email'),
    path('auth/delete-account/', DeleteAccountView.as_view(), name='delete_account'),
    path('auth/organization-members/', OrganizationMembersView.as_view(), name='organization_members'),

                             
    path('v1/', include((router.urls, 'api_v1'))),
    path('v2/', include((router.urls, 'api_v2'))),
    
                                        
    path('', include(router.urls)),
]