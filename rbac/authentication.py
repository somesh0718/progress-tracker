from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import Session


class JSONTokenAuthentication(BaseAuthentication):
    """
    Token-based authentication using JSON storage
    """
    
    def authenticate(self, request):
        """
        Authenticate the request and return a two-tuple of (user, token).
        """
        token = self.get_token_from_request(request)
        if not token:
            return None
        
        session = Session.get(token)
        if not session or not session.is_valid():
            raise AuthenticationFailed('Invalid or expired token')
        
        user = session.get_user()
        if not user or not user.is_active:
            raise AuthenticationFailed('User inactive or deleted')
        
        return (user, token)
    
    def get_token_from_request(self, request):
        """
        Extract the token from the request headers
        """
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        if auth_header and auth_header.startswith('Bearer '):
            return auth_header[7:]
        return None
    
    def authenticate_header(self, request):
        """
        Return a string to be used as the value of the `WWW-Authenticate`
        header in a `401 Unauthorized` response, or `None` if the
        authentication scheme should return `403 Permission Denied` responses.
        """
        return 'Bearer'