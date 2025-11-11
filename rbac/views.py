import json
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import User, Role, Permission, Session
from .permissions import require_permission, require_role, require_admin, require_manager_or_admin


@method_decorator(csrf_exempt, name='dispatch')
class AuthenticationView(APIView):
    """Authentication endpoints"""
    
    def post(self, request):
        """Login endpoint"""
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return Response({
                'error': 'Username and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = User.authenticate(username, password)
        if user:
            session = Session.create_for_user(user.id)
            return Response({
                'token': session.token,
                'message': 'Login successful'
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'error': 'Invalid credentials'
            }, status=status.HTTP_401_UNAUTHORIZED)


@method_decorator(csrf_exempt, name='dispatch')
class LogoutView(APIView):
    """Logout endpoint"""
    
    def post(self, request):
        """Logout user and invalidate session"""
        if hasattr(request, 'auth') and request.auth:
            session = Session.get(request.auth)
            if session:
                session.delete()
                return Response({
                    'message': 'Logout successful'
                }, status=status.HTTP_200_OK)
        
        return Response({
            'message': 'Already logged out'
        }, status=status.HTTP_200_OK)


@method_decorator(csrf_exempt, name='dispatch')
class UserView(APIView):
    """User management endpoints"""
    
    def get(self, request, user_id=None):
        """Get user(s) - requires users:read permission"""
        if not hasattr(request, 'user') or not request.user:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.has_permission('users:read'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        if user_id:
            user = User.get(user_id)
            if user:
                return Response({
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'roles': user.roles,
                    'permissions': user.get_permissions(),
                    'is_active': user.is_active
                }, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        else:
            users = User.all()
            return Response({
                'users': [{
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'roles': user.roles,
                    'permissions': user.get_permissions(),
                    'is_active': user.is_active
                } for user in users]
            }, status=status.HTTP_200_OK)
    
    def post(self, request):
        """Create user - requires users:write permission"""
        if not hasattr(request, 'user') or not request.user:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.has_permission('users:write'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        email = data.get('email')
        roles = data.get('roles', ['user'])
        
        if not username or not password:
            return Response({
                'error': 'Username and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already exists
        if User.get_by_username(username):
            return Response({
                'error': 'Username already exists'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = User(
            username=username,
            password=password,
            email=email,
            roles=roles
        )
        user.save()
        
        return Response({
            'message': 'User created successfully',
            'user_id': user.id
        }, status=status.HTTP_201_CREATED)
    
    def put(self, request, user_id):
        """Update user - requires users:write permission"""
        if not hasattr(request, 'user') or not request.user:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.has_permission('users:write'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        user = User.get(user_id)
        if not user:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        data = json.loads(request.body)
        
        if 'email' in data:
            user.email = data['email']
        if 'roles' in data:
            user.roles = data['roles']
        if 'is_active' in data:
            user.is_active = data['is_active']
        if 'password' in data:
            user.set_password(data['password'])
        
        user.save()
        
        return Response({
            'message': 'User updated successfully'
        }, status=status.HTTP_200_OK)
    
    def delete(self, request, user_id):
        """Delete user - requires users:write permission"""
        if not hasattr(request, 'user') or not request.user:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.has_permission('users:write'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        user = User.get(user_id)
        if not user:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        user.delete()
        return Response({
            'message': 'User deleted successfully'
        }, status=status.HTTP_200_OK)


@method_decorator(csrf_exempt, name='dispatch')
class ProfileView(APIView):
    """User profile management"""
    
    def get(self, request):
        """Get current user profile"""
        if not hasattr(request, 'user') or not request.user:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        return Response({
            'user': request.user.to_dict()
        }, status=status.HTTP_200_OK)
    
    def put(self, request):
        """Update current user profile"""
        if not hasattr(request, 'user') or not request.user:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.has_permission('profile:write'):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        data = json.loads(request.body)
        
        if 'email' in data:
            request.user.email = data['email']
        if 'password' in data:
            request.user.set_password(data['password'])
        
        request.user.save()
        
        return Response({
            'user': request.user.to_dict(),
            'message': 'Profile updated successfully'
        }, status=status.HTTP_200_OK)


@method_decorator(csrf_exempt, name='dispatch')
class RoleView(APIView):
    """Role management endpoints"""
    
    def get(self, request, role_id=None):
        """Get role(s) - requires admin role"""
        if not hasattr(request, 'user') or not request.user:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.has_role('admin'):
            return Response({'error': 'Admin role required'}, status=status.HTTP_403_FORBIDDEN)
        
        if role_id:
            role = Role.get(role_id)
            if role:
                return Response({'role': role.to_dict()}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'Role not found'}, status=status.HTTP_404_NOT_FOUND)
        else:
            roles = Role.all()
            return Response({
                'roles': [role.to_dict() for role in roles]
            }, status=status.HTTP_200_OK)


@method_decorator(csrf_exempt, name='dispatch')
class PermissionView(APIView):
    """Permission management endpoints"""
    
    def get(self, request):
        """Get all permissions - requires admin role"""
        if not hasattr(request, 'user') or not request.user:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.has_role('admin'):
            return Response({'error': 'Admin role required'}, status=status.HTTP_403_FORBIDDEN)
        
        permissions = Permission.all()
        return Response({
            'permissions': [permission.to_dict() for permission in permissions]
        }, status=status.HTTP_200_OK)


# Function-based views for demonstration
@csrf_exempt
@require_http_methods(["GET"])
def dashboard_view(request):
    """Dashboard view - requires dashboard:read permission"""
    if not hasattr(request, 'user') or not request.user:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    
    if not request.user.has_permission('dashboard:read'):
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    return JsonResponse({
        'message': 'Welcome to the dashboard!',
        'user': request.user.username,
        'roles': request.user.roles,
        'permissions': request.user.get_permissions()
    })


@csrf_exempt
@require_http_methods(["GET"])
@require_permission('reports:read')
def reports_view(request):
    """Reports view - requires reports:read permission"""
    return JsonResponse({
        'message': 'Here are your reports',
        'reports': [
            {'id': 1, 'name': 'Sales Report', 'date': '2025-01-01'},
            {'id': 2, 'name': 'User Activity Report', 'date': '2025-01-02'}
        ]
    })


@csrf_exempt
@require_http_methods(["POST"])
@require_permission('reports:write')
def create_report_view(request):
    """Create report view - requires reports:write permission"""
    data = json.loads(request.body)
    return JsonResponse({
        'message': 'Report created successfully',
        'report': {
            'id': 3,
            'name': data.get('name', 'New Report'),
            'created_by': request.user.username,
            'date': '2025-01-03'
        }
    })


@csrf_exempt
@require_http_methods(["GET"])
@require_admin
def admin_panel_view(request):
    """Admin panel view - requires admin role"""
    return JsonResponse({
        'message': 'Welcome to the admin panel!',
        'system_status': 'All systems operational',
        'total_users': len(User.all()),
        'total_roles': len(Role.all()),
        'total_permissions': len(Permission.all())
    })


@csrf_exempt
@require_http_methods(["GET"])
@require_manager_or_admin
def management_view(request):
    """Management view - requires manager or admin role"""
    return JsonResponse({
        'message': 'Welcome to the management interface!',
        'user_role': request.user.roles[0] if request.user.roles else 'unknown',
        'access_level': 'management'
    })
