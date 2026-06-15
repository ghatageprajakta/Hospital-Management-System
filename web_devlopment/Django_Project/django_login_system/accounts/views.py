from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from .models import CustomUser
from .forms import SignupForm, LoginForm, CustomPasswordResetForm
 
def signup_view(request):
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        messages.success(request, 'User Created Successfully')
        return redirect('login')
    return render(request, 'accounts/signup.html', {'form':form})
 
def login_view(request):
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(request,
                            username= form.cleaned_data['email'],
                            password = form.cleaned_data['password'],)
        if user:
            login(request, user)
            return redirect('home')
    return render(request, 'accounts/login.html', {'form':form})
def logout_view(request):
    logout(request)
    return redirect('login')
@login_required
def dashboard_view(request):
    return render(request,'accounts/dashboard.html')