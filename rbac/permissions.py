from rest_framework.permissions import BasePermission
from functools import wraps
from django.http import JsonResponse


class RBACPermission(BasePermission):
    """
    Custom permission class for RBAC
    """
    
    def has_permission(self, request, view):
        """
        Return `True` if permission is granted, `False` otherwise.
        """
        # Allow unauthenticated access to certain endpoints
        if hasattr(view, 'allow_unauthenticated') and view.allow_unauthenticated:
            return True
        
        # Check if user is authenticated
        if not hasattr(request, 'user') or not request.user:
            return False
        
        # Check if view has required permission
        if hasattr(view, 'required_permission'):
            return request.user.has_permission(view.required_permission)
        
        # Check if view has required role
        if hasattr(view, 'required_role'):
            return request.user.has_role(view.required_role)
        
        # Default: allow access for authenticated users
        return True


def require_permission(permission):
    """
    Decorator to require specific permission for a view function
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not hasattr(request, 'user') or not request.user:
                return JsonResponse({'error': 'Authentication required'}, status=401)
            
            if not request.user.has_permission(permission):
                return JsonResponse({'error': 'Permission denied'}, status=403)
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def require_role(role):
    """
    Decorator to require specific role for a view function
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not hasattr(request, 'user') or not request.user:
                return JsonResponse({'error': 'Authentication required'}, status=401)
            
            if not request.user.has_role(role):
                return JsonResponse({'error': 'Role required: ' + role}, status=403)
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def require_admin(view_func):
    """
    Decorator to require admin role
    """
    return require_role('admin')(view_func)


def require_manager_or_admin(view_func):
    """
    Decorator to require manager or admin role
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not hasattr(request, 'user') or not request.user:
            return JsonResponse({'error': 'Authentication required'}, status=401)
        
        if not (request.user.has_role('admin') or request.user.has_role('manager')):
            return JsonResponse({'error': 'Manager or admin role required'}, status=403)
        
        return view_func(request, *args, **kwargs)
    return wrapper