from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.http import HttpResponse, Http404
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from projects.models import Project
from tasks.models import Task
from comments.models import Comment, Attachment
from organizations.models import Organization, OrganizationMembership, OrganizationJoinRequest
from realtime.models import Notification
from .permissions import IsOrganizationMember, IsOwnerOrAdmin
from .serializers import (
    ProjectSerializer, TaskSerializer, CommentSerializer, AttachmentSerializer,
    OrganizationSerializer, OrganizationCreateSerializer, JoinOrganizationSerializer,
    OrganizationMembershipSerializer, AddMemberSerializer, OrganizationJoinRequestSerializer,
    CreateJoinRequestSerializer, ReviewJoinRequestSerializer, NotificationSerializer
)
from .filters import ProjectFilter, TaskFilter, CommentFilter
from rest_framework import serializers


class OrganizationViewSet(viewsets.ModelViewSet):
    """ViewSet for Organization CRUD operations."""
    queryset = Organization.objects.all()
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_serializer_class(self):
        if self.action == 'create':
            return OrganizationCreateSerializer
        return OrganizationSerializer

    def get_queryset(self):
                                                     
        return Organization.objects.filter(
            organizationmembership__user=self.request.user
        ).distinct()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        org = serializer.save()
        return Response(
            OrganizationSerializer(org).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['post'], url_path='join')
    def join(self, request):
        serializer = JoinOrganizationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        slug = serializer.validated_data['slug']
        org = get_object_or_404(Organization, slug=slug)
                                           
        if OrganizationMembership.objects.filter(organization=org, user=request.user).exists():
            return Response(
                {'detail': 'You are already a member of this organization.'},
                status=status.HTTP_400_BAD_REQUEST
            )
                           
        OrganizationMembership.objects.create(
            organization=org,
            user=request.user,
            role=OrganizationMembership.MembershipRole.MEMBER
        )
        return Response(
            OrganizationSerializer(org).data,
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'], url_path='add-member')
    def add_member(self, request, pk=None):
        """Add a member to the organization (OWNER/ADMIN only)"""
        from django.contrib.auth import get_user_model
        
        org = self.get_object()
        User = get_user_model()
        
        # Check if requester is OWNER or ADMIN
        membership = OrganizationMembership.objects.filter(
            organization=org,
            user=request.user
        ).first()
        
        if not membership or membership.role not in [
            OrganizationMembership.MembershipRole.OWNER,
            OrganizationMembership.MembershipRole.ADMIN
        ]:
            return Response(
                {'detail': 'Only organization owners and admins can add members.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = AddMemberSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        role = serializer.validated_data.get('role', OrganizationMembership.MembershipRole.MEMBER)
        
        user = User.objects.get(email=email)
        
        # Check if already a member
        if OrganizationMembership.objects.filter(organization=org, user=user).exists():
            return Response(
                {'detail': 'User is already a member of this organization.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create membership
        OrganizationMembership.objects.create(
            organization=org,
            user=user,
            role=role
        )
        
        return Response(
            {'detail': f'User {email} added successfully as {role}.'},
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['post'], url_path='remove-member')
    def remove_member(self, request, pk=None):
        """Remove a member from the organization (OWNER/ADMIN only)"""
        org = self.get_object()
        
        # Check if requester is OWNER or ADMIN
        membership = OrganizationMembership.objects.filter(
            organization=org,
            user=request.user
        ).first()
        
        if not membership or membership.role not in [
            OrganizationMembership.MembershipRole.OWNER,
            OrganizationMembership.MembershipRole.ADMIN
        ]:
            return Response(
                {'detail': 'Only organization owners and admins can remove members.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        user_id = request.data.get('user_id')
        if not user_id:
            return Response(
                {'detail': 'User ID is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get the membership to remove
        try:
            membership_to_remove = OrganizationMembership.objects.get(
                organization=org,
                user__id=user_id
            )
        except OrganizationMembership.DoesNotExist:
            return Response(
                {'detail': 'User is not a member of this organization.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Prevent removing the owner
        if membership_to_remove.role == OrganizationMembership.MembershipRole.OWNER:
            return Response(
                {'detail': 'Cannot remove the organization owner.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Prevent self-removal
        if membership_to_remove.user == request.user:
            return Response(
                {'detail': 'Cannot remove yourself from the organization.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user_email = membership_to_remove.user.email
        membership_to_remove.delete()
        
        return Response(
            {'detail': f'User {user_email} removed successfully.'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'], url_path='edit-member-role')
    def edit_member_role(self, request, pk=None):
        """Edit a member's role in the organization (OWNER only)"""
        org = self.get_object()
        
        # Check if requester is OWNER
        membership = OrganizationMembership.objects.filter(
            organization=org,
            user=request.user
        ).first()
        
        if not membership or membership.role != OrganizationMembership.MembershipRole.OWNER:
            return Response(
                {'detail': 'Only organization owners can edit member roles.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        user_id = request.data.get('user_id')
        new_role = request.data.get('role')
        
        if not user_id or not new_role:
            return Response(
                {'detail': 'User ID and role are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate role
        valid_roles = [role[0] for role in OrganizationMembership.MembershipRole.choices]
        if new_role not in valid_roles:
            return Response(
                {'detail': f'Invalid role. Must be one of: {valid_roles}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get the membership to edit
        try:
            membership_to_edit = OrganizationMembership.objects.get(
                organization=org,
                user__id=user_id
            )
        except OrganizationMembership.DoesNotExist:
            return Response(
                {'detail': 'User is not a member of this organization.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Prevent editing own role
        if membership_to_edit.user == request.user:
            return Response(
                {'detail': 'Cannot edit your own role.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        old_role = membership_to_edit.role
        membership_to_edit.role = new_role
        membership_to_edit.save()
        
        return Response(
            {'detail': f'User {membership_to_edit.user.email} role changed from {old_role} to {new_role}.'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['get'], url_path='members')
    def list_members(self, request, pk=None):
        """List all members of the organization"""
        org = self.get_object()
        memberships = OrganizationMembership.objects.filter(organization=org).select_related('user')
        serializer = OrganizationMembershipSerializer(memberships, many=True)
        return Response(serializer.data)


class MultiTenantModelViewSet(viewsets.ModelViewSet):
    """Base ViewSet that filters by the current organization and assigns it on creation."""
    permission_classes = [IsOrganizationMember]

    def get_queryset(self):
        if not getattr(self.request, 'organization', None):
            return self.queryset.none()
        return self.queryset.filter(organization=self.request.organization)

    def perform_create(self, serializer):
        if not getattr(self.request, 'organization', None):
            raise serializers.ValidationError("No organization selected for object creation.")
                                                                        
        serializer.save()


class ProjectViewSet(MultiTenantModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    pagination_class = None
    filter_backends = [DjangoFilterBackend]
    filterset_class = ProjectFilter
    permission_classes = [IsOrganizationMember, IsOwnerOrAdmin]

    def perform_create(self, serializer):
        serializer.save(
            organization=self.request.organization,
            created_by=self.request.user
        )


class TaskViewSet(MultiTenantModelViewSet):
    queryset = Task.objects.all().select_related('project', 'assigned_to', 'created_by')
    serializer_class = TaskSerializer
    pagination_class = None
    filter_backends = [DjangoFilterBackend]
    filterset_class = TaskFilter
    permission_classes = [IsOrganizationMember]

    def perform_create(self, serializer):
        project_id = self.request.data.get('project')
        if not project_id:
            raise serializers.ValidationError({'project': 'Project ID is required.'})
        project = get_object_or_404(Project, id=project_id, organization=self.request.organization)
        assigned_to_id = self.request.data.get('assigned_to_id')
        assigned_to_user = None
        if assigned_to_id:
            assigned_to_user = get_object_or_404(
                OrganizationMembership.objects.filter(
                    organization=self.request.organization,
                    user__id=assigned_to_id
                ).select_related('user'),
                user__id=assigned_to_id
            ).user
        serializer.save(
            project=project,
            organization=self.request.organization,
            created_by=self.request.user,
            assigned_to=assigned_to_user
        )

    @action(detail=True, methods=['get', 'post'])
    def comments(self, request, pk=None):
        task = self.get_object()
        if request.method == 'GET':
            comments = task.comments.all().select_related('author')
            serializer = CommentSerializer(comments, many=True)
            return Response(serializer.data)
        elif request.method == 'POST':
            serializer = CommentSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(task=task, organization=self.request.organization, author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)


class CommentViewSet(MultiTenantModelViewSet):
    queryset = Comment.objects.all().select_related('task__project', 'author')
    serializer_class = CommentSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = CommentFilter
    permission_classes = [IsOrganizationMember]

    def perform_create(self, serializer):
        task_id = self.request.data.get('task')
        if not task_id:
            raise serializers.ValidationError({'task': 'Task ID is required.'})
        task = get_object_or_404(Task, id=task_id, organization=self.request.organization)
        serializer.save(
            task=task,
            organization=self.request.organization,
            author=self.request.user
        )


class AttachmentViewSet(MultiTenantModelViewSet):
    queryset = Attachment.objects.all().select_related('task__project', 'comment__task__project', 'uploaded_by')
    serializer_class = AttachmentSerializer
    permission_classes = [IsOrganizationMember]

    def perform_create(self, serializer):
        task_id = self.request.data.get('task')
        comment_id = self.request.data.get('comment')
        if not task_id and not comment_id:
            raise serializers.ValidationError("Either 'task' or 'comment' must be provided.")
        if task_id and comment_id:
            raise serializers.ValidationError("Cannot associate an attachment with both a task and a comment.")
        attachment_kwargs = {
            'organization': self.request.organization,
            'uploaded_by': self.request.user,
        }
        if task_id:
            task = get_object_or_404(Task, id=task_id, organization=self.request.organization)
            attachment_kwargs['task'] = task
        elif comment_id:
            comment = get_object_or_404(Comment, id=comment_id, organization=self.request.organization)
            attachment_kwargs['comment'] = comment
        organization = self.request.organization
        try:
            organization_billing = organization.billing
        except Organization.billing.RelatedObjectDoesNotExist:
                                                                        
            from billing.models import OrganizationBilling, Plan
            free_plan = Plan.objects.filter(is_default=True).first()
            organization_billing = OrganizationBilling.objects.create(
                organization=organization,
                current_plan=free_plan,
                current_storage_bytes=0
            )
        
        file_obj = self.request.data.get('file')
        if not file_obj:
            raise serializers.ValidationError('No file provided.')
        file_size = file_obj.size
        if (organization_billing.current_storage_bytes + file_size) > organization_billing.get_max_storage_bytes:
            raise serializers.ValidationError(
                f"Storage quota exceeded. Your current plan allows {organization_billing.get_storage_gb} GB, "
                f"but you have used {organization_billing.current_storage_bytes / (1024 ** 3):.2f} GB "
                f"and this file is {file_size / (1024 ** 2):.2f} MB. Upgrade your plan."
            )
        serializer.save(**attachment_kwargs)

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download attachment file with proper headers."""
        attachment = self.get_object()
        if not attachment.file:
            raise Http404("File not found")
        
                                   
        try:
            file_handle = attachment.file.open('rb')
            response = HttpResponse(file_handle, content_type='application/octet-stream')
            response['Content-Disposition'] = f'attachment; filename="{attachment.file_name}"'
            response['Content-Length'] = attachment.file_size or 0
            return response
        except Exception as e:
            raise Http404(f"Error serving file: {str(e)}")


class OrganizationJoinRequestViewSet(viewsets.ModelViewSet):
    """ViewSet for Organization Join Request operations."""
    queryset = OrganizationJoinRequest.objects.all()
    serializer_class = OrganizationJoinRequestSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        # Filter by organization where user is owner/admin
        user_memberships = OrganizationMembership.objects.filter(
            user=self.request.user,
            role__in=[OrganizationMembership.MembershipRole.OWNER, OrganizationMembership.MembershipRole.ADMIN]
        ).values_list('organization_id', flat=True)
        
        return OrganizationJoinRequest.objects.filter(organization_id__in=user_memberships)

    @action(detail=False, methods=['post'], url_path='request')
    def create_join_request(self, request):
        """Create a join request for an organization."""
        serializer = CreateJoinRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        organization = serializer.validated_data['organization_slug']
        message = serializer.validated_data.get('message', '')
        
        # Check if already a member
        if OrganizationMembership.objects.filter(organization=organization, user=request.user).exists():
            return Response(
                {'detail': 'You are already a member of this organization.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if request already exists
        if OrganizationJoinRequest.objects.filter(
            organization=organization, 
            user=request.user, 
            status='PENDING'
        ).exists():
            return Response(
                {'detail': 'You already have a pending join request for this organization.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create join request
        join_request = OrganizationJoinRequest.objects.create(
            organization=organization,
            user=request.user,
            message=message
        )
        
        return Response(
            OrganizationJoinRequestSerializer(join_request).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=['post'], url_path='review')
    def review_join_request(self, request, pk=None):
        """Review (approve/reject) a join request (OWNER/ADMIN only)."""
        join_request = self.get_object()
        
        # Check if requester is owner/admin of the organization
        membership = OrganizationMembership.objects.filter(
            organization=join_request.organization,
            user=request.user
        ).first()
        
        if not membership or membership.role not in [
            OrganizationMembership.MembershipRole.OWNER,
            OrganizationMembership.MembershipRole.ADMIN
        ]:
            return Response(
                {'detail': 'Only organization owners and admins can review join requests.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = ReviewJoinRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        join_request.status = serializer.validated_data['status']
        join_request.review_message = serializer.validated_data.get('review_message', '')
        join_request.reviewed_by = request.user
        join_request.reviewed_at = timezone.now()
        join_request.save()
        
        return Response(
            OrganizationJoinRequestSerializer(join_request).data,
            status=status.HTTP_200_OK
        )


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user notifications."""
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

    @action(detail=True, methods=['post'], url_path='mark-read')
    def mark_read(self, request, pk=None):
        """Mark a notification as read."""
        notification = self.get_object()
        notification.is_read = True
        notification.read_at = timezone.now()
        notification.save()
        return Response({'status': 'marked as read'})

    @action(detail=False, methods=['post'], url_path='mark-all-read')
    def mark_all_read(self, request):
        """Mark all notifications as read."""
        Notification.objects.filter(user=request.user, is_read=False).update(
            is_read=True, 
            read_at=timezone.now()
        )
        return Response({'status': 'all notifications marked as read'})

    @action(detail=False, methods=['get'], url_path='unread-count')
    def unread_count(self, request):
        """Get count of unread notifications."""
        count = Notification.objects.filter(user=request.user, is_read=False).count()
        return Response({'unread_count': count})