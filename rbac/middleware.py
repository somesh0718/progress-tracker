from django.utils.deprecation import MiddlewareMixin
from .authentication import JSONTokenAuthentication


class RBACMiddleware(MiddlewareMixin):
    """
    Middleware to handle RBAC authentication
    """
    
    def process_request(self, request):
        """
        Process the request and authenticate user if token is present
        """
        auth = JSONTokenAuthentication()
        try:
            user_auth = auth.authenticate(request)
            if user_auth:
                request.user, request.auth = user_auth
            else:
                request.user = None
                request.auth = None
        except Exception:
            request.user = None
            request.auth = None
        
        return None