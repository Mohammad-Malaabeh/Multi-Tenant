from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

                                                

def signup_view(request):
    """Redirect signup to Angular frontend"""
    return redirect('http://localhost:4200/accounts/signup')

def login_view(request):
    """Redirect login to Angular frontend"""
    return redirect('http://localhost:4200/accounts/login')

def logout_view(request):
    """Handle logout and redirect to Angular frontend"""
    from django.contrib.auth import logout
    logout(request)
    return redirect('http://localhost:4200/accounts/login')

@login_required
def profile_view(request):
    """Redirect profile to Angular frontend"""
    return redirect('http://localhost:4200/accounts/profile')

def home_view(request):
    """Redirect home to Angular frontend"""
    return redirect('http://localhost:4200/')