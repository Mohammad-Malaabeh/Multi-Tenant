from rest_framework import permissions
from organizations.models import OrganizationMembership

class IsOrganizationMember(permissions.BasePermission):
    """
    Custom permission to only allow members of the active organization to access an object.
    Assumes `request.organization` is set by the middleware.
    """
    message = 'You are not a member of the current organization or no organization is selected.'

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False

        if not request.organization:
                                                                                     
            return False

                                                                         
        return OrganizationMembership.objects.filter(
            organization=request.organization,
            user=request.user
        ).exists()

    def has_object_permission(self, request, view, obj):
                                  
                                                                                     
        if hasattr(obj, 'organization'):
            return obj.organization == request.organization and \
                   OrganizationMembership.objects.filter(
                       organization=request.organization,
                       user=request.user
                   ).exists()
        return False                                               

class IsOwnerOrAdmin(IsOrganizationMember):
    """
    Custom permission to only allow owners or admins of the organization to modify objects.
    Assumes `request.organization` is set by the middleware.
    """
    message = 'You are not an owner or admin of this organization.'

    def has_permission(self, request, view):
                                                            
        if not super().has_permission(request, view):
            return False

                                                                  
        if request.method in permissions.SAFE_METHODS:
            return True

                                                               
                                                                                
                                                                                  
        return OrganizationMembership.objects.filter(
            organization=request.organization,
            user=request.user,
            role__in=[OrganizationMembership.MembershipRole.OWNER, OrganizationMembership.MembershipRole.ADMIN]
        ).exists()

    def has_object_permission(self, request, view, obj):
                                                                  
        if request.method in permissions.SAFE_METHODS:
            return super().has_object_permission(request, view, obj)

                                                                       
        if hasattr(obj, 'organization'):
            if obj.organization != request.organization:
                return False                                     

                                                                 
            return OrganizationMembership.objects.filter(
                organization=request.organization,
                user=request.user,
                role__in=[OrganizationMembership.MembershipRole.OWNER, OrganizationMembership.MembershipRole.ADMIN]
            ).exists()
        return False