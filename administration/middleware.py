from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse
from .models import SiteSettings

class AdminModerationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            # Check if user is banned
            if hasattr(request.user, 'profile') and request.user.profile.is_banned:
                # Allow them to see the logout page but nothing else
                if not request.path.startswith(reverse('accounts:logout')):
                    return render_banned_response(request, request.user.profile.ban_reason)
        
        # Check for maintenance mode (exclude staff/superusers)
        settings, created = SiteSettings.objects.get_or_create(id=1)
        if settings.maintenance_mode and not request.user.is_staff:
            # Avoid redirect loop for maintenance page if you have one, 
            # for now just show a message or redirect to a simple page
            if not request.path.startswith('/maintenance/'): # Placeholder path
                pass # You could return a custom response here
                
        response = self.get_response(request)
        return response

def render_banned_response(request, reason):
    from django.shortcuts import render
    return render(request, 'administration/banned.html', {'reason': reason})
