from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from .forms import CustomerRegistrationForm, LawyerRegistrationForm
from allauth.socialaccount.models import SocialAccount
from .models import Customer, Lawyer
from django.http import HttpResponseBadRequest
from django.urls import reverse


@login_required
def choose_role(request):
    try:
        # Retrieve the SocialAccount object associated with the current user
        social_account = SocialAccount.objects.get(provider='google', user=request.user)
        
        # Check if the user is a lawyer or customer based on the existence of their Google ID in respective tables
        if Lawyer.objects.filter(google_id=social_account.uid).exists():
            user = Lawyer.objects.get(google_id=social_account.uid)
            user_role = 'lawyer'
        elif Customer.objects.filter(google_id=social_account.uid).exists():
            user = Customer.objects.get(google_id=social_account.uid)
            user_role = 'customer'
        else:
            # Handle case where user exists in Google authentication table but has not been registered into a role
            return render(request, 'choose_role.html')  # Render a template to allow user to register into a role

        if user.registration_complete:
            # Redirect to dashboard with role and UID as query parameters
            return redirect(reverse('dashboard', kwargs={'user_role': user_role, 'user_identifier': social_account.uid}))
        else:
            return render(request, 'choose_role.html')
    except SocialAccount.DoesNotExist:
        # Handle case where SocialAccount does not exist
        return redirect('logout')


@login_required
def register(request):
    if request.method == 'POST':
        role = request.POST.get('role')
        if role == 'lawyer':
            return redirect('register_lawyer')
        else:
            return redirect('register_customer')
    return render(request, 'register.html')


def register_customer(request):
    role = 'customer'  # Set the role explicitly
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            form.instance.google_id = get_google_id(request.user)
            form.instance.email = request.user.email
            user = form.save(commit=False)
            user.registration_complete = True  # Set registration_complete to True
            user.save()
            return redirect('dashboard', user_role=role, user_identifier=form.instance.google_id)
    else:
        initial_data = {}
        if request.user.is_authenticated and request.user.email:
            initial_data['email'] = request.user.email
            initial_data['google_id'] = get_google_id(request.user)
        form = CustomerRegistrationForm(initial=initial_data)
    return render(request, 'register.html', {'form': form, 'role': role})


def register_lawyer(request):
    role = 'lawyer'  # Set the role explicitly
    if request.method == 'POST':
        form = LawyerRegistrationForm(request.POST)
        if form.is_valid():
            form.instance.google_id = get_google_id(request.user)
            form.instance.email = request.user.email
            lawyer = form.save(commit=False)
            lawyer.registration_complete = True  # Set registration_complete to True
            lawyer.save()
            return redirect('dashboard', user_role=role, user_identifier=form.instance.google_id)
    else:
        initial_data = {}
        if request.user.is_authenticated and request.user.email:
            initial_data['email'] = request.user.email
            initial_data['google_id'] = get_google_id(request.user)
        form = LawyerRegistrationForm(initial=initial_data)
    return render(request, 'register.html', {'form': form, 'role': role})


def get_google_id(user):
    social_account = SocialAccount.objects.get(user=user)
    return social_account.uid


def home(request):
    logout(request)
    return render(request, 'home.html')


def logout_view(request):
    logout(request)
    return redirect('/')


from django.http import HttpResponseBadRequest
from allauth.socialaccount.models import SocialAccount

@login_required
def dashboard(request, user_role=None, user_identifier=None):
    if not user_role or not user_identifier:
        return HttpResponseBadRequest("Role and UID are required.")

    try:
        # Retrieve the SocialAccount object associated with the current user
        social_account = SocialAccount.objects.get(provider='google', user=request.user)
        
        # Extract relevant Google parameters from the SocialAccount object
        google_params = {
            'provider': social_account.provider,
            'uid': social_account.uid,
        }
        
        # Include all extra_data parameters from the SocialAccount
        for key, value in social_account.extra_data.items():
            google_params[key] = value

        # Combine user parameters with Google parameters
        user_parameters = {
            'user_role': user_role,
            'user_identifier': user_identifier,
            **google_params
        }

        # Render the dashboard template with the received parameters
        return render(request, 'dashboard.html', user_parameters)
    except SocialAccount.DoesNotExist:
        # Handle case where SocialAccount does not exist
        return HttpResponseBadRequest("SocialAccount does not exist for the user.")


## chatbot integration
# views.py
from .utils import get_completion
from .utils import get_legal_category, get_legal_advice

def collect_messages(prompt, context):
    category = get_legal_category(prompt)
    legal_advice = get_legal_advice(prompt, category)
    
    context.append({'role': 'user', 'content': prompt})
    context.append({'role': 'assistant', 'content': legal_advice})
    
    return category, legal_advice



from django.http import JsonResponse

def generate_completion_view(request):
    if request.method == 'POST':
        prompt = request.POST.get('prompt')
        if prompt:
            completion = get_completion(prompt)
            return JsonResponse({'prompt': prompt, 'completion': completion})
        else:
            return JsonResponse({'error': 'No prompt provided'}, status=400)
    else:
        return JsonResponse({'error': 'Only POST requests are supported'}, status=400)



    