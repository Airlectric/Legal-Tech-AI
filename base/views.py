from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.shortcuts import render, redirect
from .forms import UserRegistrationForm, LawyerRegistrationForm

from django.contrib.auth.models import User

@login_required
def choose_role(request):
    return render(request, 'choose_role.html')

@login_required
def register(request):
    if request.method == 'POST':
        role = request.POST.get('role')
        if role == 'lawyer':
            return redirect('register_lawyer')
        else:
            return redirect('register_user')
    return render(request, 'register.html')

def register_user(request):
    role = 'user'  # Set the role explicitly
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form, 'role': role})

def register_lawyer(request):
    role = 'lawyer'  # Set the role explicitly
    if request.method == 'POST':
        form = LawyerRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = LawyerRegistrationForm()
    return render(request, 'register.html', {'form': form, 'role': role})



def home(request):
    return render(request, 'home.html')

def logout_view(request):
    logout(request)
    return redirect('/')

def dashboard(request):
    return render(request, 'dashboard.html')
