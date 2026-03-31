from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.generic import CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib.auth.models import User
from .models import Profile, FriendRequest

from administration.models import SiteSettings

class SignUpView(CreateView):
    model = User
    fields = ['username', 'password']
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('accounts:login')

    def post(self, request, *args, **kwargs):
        settings, created = SiteSettings.objects.get_or_create(id=1)
        if not settings.registrations_enabled:
            messages.error(request, "New registrations are currently disabled by the administrator.")
            return render(request, self.template_name)
            
        username = request.POST.get('username')
        password = request.POST.get('password')
        if not username or not password:
            messages.error(request, "Username and password are required.")
            return render(request, self.template_name)
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, self.template_name)
        
        user = User.objects.create_user(username=username, password=password)
        messages.success(request, "Account created successfully! Please log in.")
        return redirect(self.success_url)

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('accounts:login')

@login_required
def profile_view(request, username=None):
    if username:
        user = User.objects.get(username=username)
    else:
        user = request.user
    return render(request, 'accounts/profile.html', {'profile_user': user})

@login_required
def edit_profile(request):
    if request.method == 'POST':
        # Simple implementation for profile edit logic
        profile = request.user.profile
        profile.bio = request.POST.get('bio', profile.bio)
        if 'photo' in request.FILES:
            profile.photo = request.FILES['photo']
        profile.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('accounts:profile')
    return render(request, 'accounts/edit_profile.html')

@login_required
def search_users(request):
    query = request.GET.get('q')
    if query:
        users = User.objects.filter(username__icontains=query).exclude(id=request.user.id)
    else:
        users = User.objects.none()
    return render(request, 'accounts/search.html', {'users': users, 'query': query})

@login_required
def send_friend_request(request, username):
    receiver = get_object_or_404(User, username=username)
    if receiver != request.user:
        FriendRequest.objects.get_or_create(sender=request.user, receiver=receiver)
        messages.success(request, f"Friend request sent to {username}")
    return redirect('accounts:profile_user', username=username)

@login_required
def accept_friend_request(request, request_id):
    friend_request = get_object_or_404(FriendRequest, id=request_id, receiver=request.user)
    # Add to friends list
    request.user.profile.friends.add(friend_request.sender)
    friend_request.sender.profile.friends.add(request.user)
    friend_request.is_active = False
    friend_request.save()
    messages.success(request, f"Friend request from {friend_request.sender.username} accepted")
    return redirect('accounts:profile')
