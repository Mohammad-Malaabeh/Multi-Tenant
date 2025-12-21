from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .serializers import UserRegisterSerializer, UserSerializer

User = get_user_model()


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
                                       
        data['user'] = UserSerializer(self.user).data
        return data


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = UserRegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            'user': UserSerializer(user).data,
            'message': 'User created successfully. Please login.'
        }, status=status.HTTP_201_CREATED)


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
    def patch(self, request):
        """Update user profile"""
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def put(self, request):
        """Update user profile"""
        serializer = UserSerializer(request.user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Change user password"""
        current_password = request.data.get('current_password')
        new_password = request.data.get('new_password')

        if not current_password or not new_password:
            return Response({
                'error': 'Current password and new password are required.'
            }, status=status.HTTP_400_BAD_REQUEST)

                                 
        if not request.user.check_password(current_password):
            return Response({
                'error': 'Current password is incorrect.'
            }, status=status.HTTP_400_BAD_REQUEST)

                               
        try:
            validate_password(new_password, request.user)
        except ValidationError as e:
            return Response({
                'error': ' '.join(e.messages)
            }, status=status.HTTP_400_BAD_REQUEST)

                         
        request.user.set_password(new_password)
        request.user.save()

        return Response({
            'message': 'Password changed successfully.'
        })


class DeleteAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        """Delete user account"""
                                                                                 
        password = request.data.get('password')

        if not password:
            return Response({
                'error': 'Password is required to delete account.'
            }, status=status.HTTP_400_BAD_REQUEST)

                         
        if not request.user.check_password(password):
            return Response({
                'error': 'Password is incorrect.'
            }, status=status.HTTP_400_BAD_REQUEST)

                                                             
        request.user.delete()

        return Response({
            'message': 'Account deleted successfully.'
        })
    
    def post(self, request):
        """Delete user account (alternative method for compatibility)"""
        return self.delete(request)


class ChangeEmailView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Change user email address"""
        new_email = request.data.get('new_email')
        password = request.data.get('password')

        if not new_email or not password:
            return Response({
                'error': 'New email and password are required.'
            }, status=status.HTTP_400_BAD_REQUEST)

                                 
        if not request.user.check_password(password):
            return Response({
                'error': 'Current password is incorrect.'
            }, status=status.HTTP_400_BAD_REQUEST)

                                                      
        if new_email == request.user.email:
            return Response({
                'error': 'New email must be different from current email.'
            }, status=status.HTTP_400_BAD_REQUEST)

                                                         
        if User.objects.filter(email=new_email).exists():
            return Response({
                'error': 'This email address is already in use.'
            }, status=status.HTTP_400_BAD_REQUEST)

                      
        request.user.email = new_email
        request.user.save()

        return Response({
            'message': 'Email updated successfully.',
            'user': UserSerializer(request.user).data
        })


class OrganizationMembersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get list of organization members for task assignment"""
        from organizations.models import OrganizationMembership
        
                                                                          
        membership = OrganizationMembership.objects.filter(user=request.user).first()
        
        if not membership:
            return Response({
                'error': 'User is not a member of any organization.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        organization = membership.organization
        
                                             
        memberships = OrganizationMembership.objects.filter(organization=organization)
        members = []
        
        for membership in memberships:
            user = membership.user
            members.append({
                'id': str(user.id),
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'full_name': f"{user.first_name} {user.last_name}".strip() or user.email
            })
        
        return Response(members)
