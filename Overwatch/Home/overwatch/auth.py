from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .models import Agent


class AgentAPIKeyAuthentication(BaseAuthentication):
    """
    Custom authentication for AI agents using API keys.
    Agents authenticate by providing their API key in the X-API-Key header.
    """
    
    def authenticate(self, request):
        api_key = request.headers.get('X-API-Key')
        if not api_key:
            # Try to get from request data for backward compatibility
            api_key = request.data.get('api_key') if hasattr(request, 'data') else None
        
        if not api_key:
            return None  # No authentication attempted
        
        try:
            agent = Agent.objects.get(api_key=api_key)
            return (agent, None)  # Return (user, auth)
        except Agent.DoesNotExist:
            raise AuthenticationFailed('Invalid API key')
    
    def authenticate_header(self, request):
        return 'X-API-Key'
