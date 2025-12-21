from rest_framework import serializers
from django.contrib.auth import get_user_model
from organizations.models import Organization, OrganizationMembership, OrganizationJoinRequest
from projects.models import Project
from tasks.models import Task
from comments.models import Comment, Attachment
from realtime.models import Notification

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name']
                                      

class UserRegisterSerializer(serializers.ModelSerializer):
    password1 = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'password1', 'password2']

    def validate(self, attrs):
        if attrs['password1'] != attrs['password2']:
            raise serializers.ValidationError({"password2": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password1')
        user = User.objects.create_user(password=password, **validated_data)
        user.is_active = True                                                   
        user.save()
        return user


class OrganizationSerializer(serializers.ModelSerializer):
    member_count = serializers.SerializerMethodField()
    owner_email = serializers.EmailField(source='owner.email', read_only=True)

    class Meta:
        model = Organization
        fields = ['id', 'name', 'slug', 'owner', 'owner_email', 'member_count', 'created_at', 'updated_at']
        read_only_fields = ['owner', 'created_at', 'updated_at']

    def get_member_count(self, obj):
        return OrganizationMembership.objects.filter(organization=obj).count()


class OrganizationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ['name', 'slug']

    def validate_name(self, value):
        """Ensure organization name is unique"""
        if Organization.objects.filter(name=value).exists():
            raise serializers.ValidationError("An organization with this name already exists.")
        return value

    def validate_slug(self, value):
        """Ensure organization slug is unique"""
        if Organization.objects.filter(slug=value).exists():
            raise serializers.ValidationError("An organization with this slug already exists.")
        return value

    def create(self, validated_data):
        request = self.context.get('request')
        org = Organization.objects.create(**validated_data, owner=request.user)
                                 
        OrganizationMembership.objects.create(
            organization=org,
            user=request.user,
            role=OrganizationMembership.MembershipRole.OWNER
        )
        return org


class JoinOrganizationSerializer(serializers.Serializer):
    slug = serializers.CharField()

    def validate_slug(self, value):
                             
        if Organization.objects.filter(slug=value).exists():
            return value
        
                             
        try:
            org = Organization.objects.get(name=value)
            return org.slug
        except Organization.DoesNotExist:
            pass
            
        raise serializers.ValidationError("Organization not found with this slug or name.")


class OrganizationMembershipSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = OrganizationMembership
        fields = ['id', 'user', 'role', 'joined_at']
        read_only_fields = ['id', 'joined_at']


class AddMemberSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role = serializers.ChoiceField(
        choices=OrganizationMembership.MembershipRole.choices,
        default=OrganizationMembership.MembershipRole.MEMBER
    )
    
    def validate_email(self, value):
        """Ensure user exists"""
        try:
            User.objects.get(email=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("No user found with this email address.")
        return value


class ProjectSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)

    class Meta:
        model = Project
        fields = ['id', 'name', 'description', 'status', 'created_by', 'organization', 'organization_name', 'created_at', 'updated_at']
        read_only_fields = ['organization', 'created_by', 'created_at', 'updated_at']

class TaskSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    assigned_to_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source='assigned_to', write_only=True, required=False, allow_null=True
    )
    project_name = serializers.CharField(source='project.name', read_only=True)

    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status', 'priority', 'due_date',
                  'project', 'project_name', 'organization', 'created_by', 'assigned_to', 'assigned_to_id',
                  'created_at', 'updated_at']
        read_only_fields = ['organization', 'created_by', 'created_at', 'updated_at']

    def to_representation(self, instance):
        """Custom representation to handle assigned_to display"""
        data = super().to_representation(instance)
        
                                                                     
        if data['assigned_to']:
            assigned_user = data['assigned_to']
            if isinstance(assigned_user, dict):
                                                                              
                first_name = assigned_user.get('first_name', '')
                last_name = assigned_user.get('last_name', '')
                email = assigned_user.get('email', '')
                
                if first_name or last_name:
                    name = f"{first_name} {last_name}".strip()
                    if email and name != email:
                        data['assigned_to'] = f"{name} ({email})"
                    else:
                        data['assigned_to'] = name
                else:
                    data['assigned_to'] = email
        else:
            data['assigned_to'] = 'Unassigned'
            
        return data

class AttachmentSerializer(serializers.ModelSerializer):
    uploaded_by = UserSerializer(read_only=True)
    signed_url = serializers.SerializerMethodField()
    thumbnail_url = serializers.SerializerMethodField()

    class Meta:
        model = Attachment
        fields = ['id', 'file', 'file_name', 'file_type', 'file_size', 'thumbnail',
                  'task', 'comment', 'organization', 'uploaded_by', 'uploaded_at',
                  'signed_url', 'thumbnail_url']
        read_only_fields = ['file_name', 'file_type', 'file_size', 'thumbnail',
                            'task', 'comment', 'organization', 'uploaded_by', 'uploaded_at']
        extra_kwargs = {
            'file': {'write_only': True},
            'thumbnail': {'read_only': True}
        }

    def get_signed_url(self, obj):
        request = self.context.get('request')
        if request and obj.file:
            return obj.get_signed_url()
        return None

    def get_thumbnail_url(self, obj):
        request = self.context.get('request')
        if request and obj.thumbnail:
            return obj.get_thumbnail_url()
        return None

class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    task_title = serializers.CharField(source='task.title', read_only=True)
    attachments = AttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'content', 'task', 'task_title', 'organization', 'author', 'created_at', 'updated_at', 'attachments']
        read_only_fields = ['organization', 'author', 'created_at', 'updated_at']
        extra_kwargs = {
            'task': {'write_only': True}
        }


class OrganizationJoinRequestSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    organization = OrganizationSerializer(read_only=True)
    reviewed_by = UserSerializer(read_only=True)

    class Meta:
        model = OrganizationJoinRequest
        fields = ['id', 'organization', 'user', 'status', 'message', 'requested_at', 
                  'reviewed_at', 'reviewed_by', 'review_message']
        read_only_fields = ['id', 'user', 'requested_at', 'reviewed_at', 'reviewed_by']


class CreateJoinRequestSerializer(serializers.Serializer):
    organization_slug = serializers.CharField()
    message = serializers.CharField(required=False, allow_blank=True)

    def validate_organization_slug(self, value):
        try:
            organization = Organization.objects.get(slug=value)
            return organization
        except Organization.DoesNotExist:
            raise serializers.ValidationError("Organization not found.")


class ReviewJoinRequestSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=OrganizationJoinRequest.RequestStatus.choices)
    review_message = serializers.CharField(required=False, allow_blank=True)

    def validate_status(self, value):
        if value not in ['APPROVED', 'REJECTED']:
            raise serializers.ValidationError("Status must be APPROVED or REJECTED.")
        return value


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'notification_type', 'title', 'message', 'is_read', 'read_at', 
                  'created_at', 'metadata']
        read_only_fields = ['id', 'created_at', 'read_at']