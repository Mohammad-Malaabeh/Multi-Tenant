"""
API Versioning utilities and version negotiation.
Supports header-based and URL-based versioning.
"""
from rest_framework.versioning import (
    NamespaceVersioning,
    URLPathVersioning,
    AcceptHeaderVersioning
)
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status


class CustomAPIVersioning(URLPathVersioning):
    """
    URL-based versioning: /api/v1/projects/
    """
    default_version = 'v1'
    allowed_versions = ['v1', 'v2']
    version_param = 'version'


class APIVersionInfoView(APIView):
    """
    API version information endpoint.
    Shows supported API versions and deprecation notices.
    """
    permission_classes = []
    
    def get(self, request):
        return Response({
            'current_version': 'v1',
            'supported_versions': ['v1', 'v2'],
            'deprecated_versions': [],
            'api_documentation': '/api/schema/swagger-ui/',
            'changelog': {
                'v1': {
                    'release_date': '2024-01-01',
                    'status': 'stable',
                    'description': 'Initial API release'
                },
                'v2': {
                    'release_date': '2024-06-01',
                    'status': 'beta',
                    'description': 'Enhanced filters and pagination',
                    'breaking_changes': []
                }
            }
        })
