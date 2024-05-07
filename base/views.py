from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.core.mail import send_mail
from django.urls import reverse
from django.utils import timezone
from django.test import RequestFactory

## chatbot integration
from .utils import get_legal_category, get_legal_advice,get_completion

from .models import (
    MatchmakingDetails,
    ChatHistory,
    Notification,
    Lawyer,
    Customer,
)

from allauth.socialaccount.models import SocialAccount
from django.contrib.auth.models import User
from allauth.socialaccount.models import SocialAccount

from .matchalgo import (
    get_matched_customers,
    extract_customer_details,
    send_match_notification_email,
    calculate_similarity,
    update_lawyer_page,
)

from .forms import CustomerRegistrationForm, LawyerRegistrationForm

import json
import re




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
            # Redirect to the dashboard upon successful registration
            return redirect('dashboard', user_role=role, user_identifier=form.instance.google_id)
        else:
            # Print form errors to the console
            print(form.errors)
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
        
        # Fetch chat history for the current user
        chat_history = ChatHistory.objects.filter(user=request.user)

        # Pass chat history to the dashboard template
        user_parameters['chat_history'] = chat_history

        # Render the dashboard template with the received parameters
        return render(request, 'dashboard.html', user_parameters)
    except SocialAccount.DoesNotExist:
        # Handle case where SocialAccount does not exist
        return HttpResponseBadRequest("SocialAccount does not exist for the user.")


def collect_messages(prompt, context):
    category = get_legal_category(prompt)
    legal_advice = get_legal_advice(prompt, category)
    
    context.append({'role': 'user', 'content': prompt})
    context.append({'role': 'assistant', 'content': legal_advice})
    
    return category, legal_advice

from .ai.use_embeddings import UseEmbedding 
import asyncio

@login_required
def generate_completion_view(request):
    if request.method == 'POST':
        prompt = request.POST.get('prompt')
        verbose = request.POST.get('verbose', 'false') == 'true' # Check if verbose is true
        print(verbose)
        if prompt:

             # Ask a question and retrieve the answer asynchronously
            use_embedding = UseEmbedding()
            laws = use_embedding.ask_question(prompt+" , state the article,clause, and exact law content")
            print(laws)
            

            legal_categories = f'''
                "Constitutional Law", "Administrative Law", "Criminal Law", "Civil Law", "International Law",
                "Commercial Law", "Labor and Employment Law", "Environmental Law", "Intellectual Property Law",
                "Family Law", "Tax Law", "Real Estate Law", "Healthcare Law", "Banking and Finance Law",
                "Immigration Law", "Consumer Protection Law", "Contract Law", "Tort Law", "Admiralty and Maritime Law",
                "Antitrust and Competition Law", "Bankruptcy Law", "Election Law", "Energy Law", "Entertainment Law",
                "Equity and Trusts Law", "Human Rights Law", "Insurance Law", "Land Use and Zoning Law", "Military Law",
                "Privacy Law", "Public Health Law", "Public International Law", "Securities Law", "Sports Law",
                "Technology Law", "Transportation Law", "Urban Planning Law", "Water Law", "Animal Law", "Education Law",
                "Media Law", "Agricultural Law", "Aviation Law", "Space Law", "Charity Law", "Gaming Law",
                "Hospitality Law", "International Trade Law", "Religious Law"
                '''

            # Final prompt including user input and bot instructions
            Response_format = f'''
        
            <h4>Legal Issue:</h4>Legal Issue: {prompt}
            <hr>
            
            <h4>Source Of Legal Advice:</h4>
            Legal advice based on the Ghanaian 1992 Constitution. 
            Referenced relevant articles or sections of the constitution to support advice.
            
            <hr>
            <h4>Additional Details:</h4>
            <ul>
                <li>Category of Law: [Specify the specific category of law related to the legal issue]</li>
                <li>Level of Crime: [If applicable, specify the level of crime involved]</li>
                <li>Legal Precedents: [If available, cite any relevant legal precedents or cases]</li>
                <li>Mitigating Factors: [Consider any mitigating factors that may affect the legal advice]</li>
            </ul>

             <h4>Legal Advice:</h4>
            <hr>
            <ol>
                <li>[State exactly one of the relevant laws relating closely to the issue, State the output by article, clause and law content.]</li>
                <li>[Explain how the chosen law applies to the situation described in the prompt.]</li>
                <li>[Provide additional context or advice if necessary.]</li>
            </ol>
            
            '''

            # Instructions provided to the bot
            bot_instructions = f'''
            Perform the following actions:
            1. Summarize the legal issue provided in the prompt in the triple back ticks: ``` {prompt} ```
            2. Choose a category of law strictly based on this list of laws : {legal_categories}
            2. Provide legal advice based on the Ghanaian 1992 Constitution for the legal issue based on the:{laws}.
            3. Include relevant legal precedents or cases if applicable for the legal issue.
            4. Your response should be in a conversational and informative style.
            5. Use proper HTML tags and Bootstrap styling to format your response in the Response_format in the double back ticks: ``{Response_format}``
            '''

            if verbose:
                # Include verbose instructions
                bot_instructions += f'''
                Each section of the Legal Advice section should be at least 50 words per point and include:
                
                <h4>Practical Scenarios:</h4>
                <hr>
                <p>For a more detailed understanding, we'll illustrate two practical scenarios relevant to your legal issue:</p>
                <ol>
                    <li>
                        <h5>Scenario 1: [Describe the first practical scenario here]</h5>
                        <p>
                            In Scenario 1, we'll explore a common situation that aligns with your legal issue. We'll provide a detailed analysis of the legal principles involved and how they apply to the scenario. Additionally, we'll offer recommendations and potential outcomes based on different courses of action.
                        </p>
                    </li>
                    <li>
                        <h5>Scenario 2: [Describe the second practical scenario here]</h5>
                        <p>
                            Scenario 2 will further delve into another aspect of your legal issue, providing a nuanced perspective. We'll examine real-life examples or hypothetical situations to illustrate the practical implications of various legal approaches. This scenario will enhance your understanding and assist in making informed decisions.
                        </p>
                    </li>
                </ol>
                '''


            # # Get completion from OpenAI API
            completion = get_completion(bot_instructions)

            # Save chat history in the database
            ChatHistory.objects.create(
                user=request.user,
                prompt=prompt,
                completion=completion
            )

            # Format completion with HTML tags and Bootstrap styling
            formatted_completion = f'''
            <div class="container">
                <div class="row justify-content-center">
                    <div class="col-lg-12 col-md-8">
                        <div class="card ">
                            <div class="card-body">
                                <h5 class="card-title">Legal Assistant's Response</h5>
                                <hr>
                                {completion}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            '''

            return JsonResponse({'prompt': prompt, 'completion': formatted_completion})
        else:
            return JsonResponse({'error': 'No prompt provided'}, status=400)
    else:
        return JsonResponse({'error': 'Only POST requests are supported'}, status=400)


@login_required
def get_latest_chat_history(request):
    # Retrieve the most recent chat history entry
    latest_entry = ChatHistory.objects.latest('created_at')
    
    # Extract category of law from the completion
    category_match = re.search(r'Category of Law: ([\w\s]+)', latest_entry.completion)
    if category_match:
        category = category_match.group(1)
    else:
        category = "Unknown"

    # Prepare the data to be sent to the page
    data = {
        'prompt': latest_entry.prompt,
        'category': category,
        'created_at': latest_entry.created_at.strftime("%Y-%m-%d %H:%M:%S")
    }

    return JsonResponse(data)



@login_required
def initiate_matchmaking(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        customer_case_category = data.get('customer_case_category')
        current_time = data.get('current_time')
        customer_details = {
            'customer_name': data.get('customer_name'),
            'customer_email': data.get('customer_email'),
            'customer_pic': data.get('customer_pic'),
            'user_role': data.get('user_role'),
            'user_identifier': data.get('user_identifier'),
            'category': data.get('customer_case_category'),
        }

        # Retrieve customer details from the Customer model
        try:
            customer = Customer.objects.get(google_id=data.get('user_identifier'))
            latest_entry = ChatHistory.objects.latest('created_at')
            # Include additional customer details
            customer_details.update({
                'prompt': latest_entry.prompt,
                'completion': latest_entry.completion,
                'communication_method': customer.communication_method,
                'phone_number': customer.phone_number,
                'budget': customer.budget,
                'location': customer.location,
                'language_preferences': customer.language_preferences,
                'registration_complete': customer.registration_complete,
                # Add more fields as needed
            })

        except Customer.DoesNotExist:
            return JsonResponse({'message': 'Customer not found.'}, status=404)

        # Query available lawyers who specialize in the relevant category of law
        available_lawyers = Lawyer.objects.filter(legal_specialization__icontains=customer_case_category)

        # Implement matching algorithm to prioritize and select the best-matched lawyer
        best_matched_lawyer = None
        max_similarity = 0
        for lawyer in available_lawyers:
            # Calculate similarity score between customer details and lawyer preferences
            similarity_score = calculate_similarity(customer_details, lawyer)
            if similarity_score > max_similarity:
                max_similarity = similarity_score
                best_matched_lawyer = lawyer

        if best_matched_lawyer:
            # Update lawyer's page with notification
            print(best_matched_lawyer.google_id)
            update_lawyer_page(best_matched_lawyer.google_id, customer_details)

            # Send email notification to the lawyer
            send_match_notification_email(best_matched_lawyer.google_id, customer_details)

              # Fetch current notification count from the database
            notification = get_object_or_404(Notification, pk=1)
            current_count = notification.count

            # Increment the notification count
            notification.count = current_count + 1
            notification.save()

            # Return JSON response with lawyer's ID and matchmaking success message
            return JsonResponse({'lawyer_id': best_matched_lawyer.id, 'matchmaking_successful': True})
        else:
            return JsonResponse({'message': 'No matching lawyer found.'}, status=404)
    else:
        return JsonResponse({'message': 'Invalid request method.'}, status=405)



def get_matched_customers(request):
    # Retrieve matched customers for the current user (lawyer)
    matched_customers = MatchmakingDetails.objects.filter(lawyer=request.user)
    
    # Serialize matched customers data
    data = [{
        'id':customer.id,
        'customer_name': customer.customer_name,
        'customer_email': customer.customer_email,
        'customer_pic': customer.customer_pic,
        'prompt': customer.prompt,
        'completion': customer.completion,
        'communication_method': customer.communication_method,
        'budget': customer.budget,
        'location': customer.location,
        'language_preferences': customer.language_preferences,
    } for customer in matched_customers]
    
    return JsonResponse(data, safe=False)



def customer_details(request, customer_id, prev_url):
    try:
        # Retrieve the matched customer details
        customer = MatchmakingDetails.objects.get(id=customer_id)
        return render(request, 'customer_details.html', {'customer': customer, 'prev_url': prev_url})
    except MatchmakingDetails.DoesNotExist:
        # Handle case where customer is not found
        return render(request, 'customer_not_found.html')

from django.shortcuts import redirect



def view_matched_customer(request, customer_id):
    # Retrieve matched customer details
    customer = MatchmakingDetails.objects.get(id=customer_id)
    # Get the previous URL from the request object
    prev_url = request.META.get('HTTP_REFERER', '/')
    # Redirect to the customer detail page with the previous URL as a parameter
    return redirect('customer_details', customer_id=customer.id, prev_url=prev_url)


def lawyer_details(request, lawyer_id):
    try:
        lawyer = Lawyer.objects.get(pk=lawyer_id)
    except Lawyer.DoesNotExist:
        return HttpResponseNotFound("Lawyer not found")

    try:
        social_account = SocialAccount.objects.get(uid=lawyer.google_id, provider='google')
        user = social_account.user
        picture_url = social_account.extra_data.get('picture')
        # Concatenate given_name and family_name to get full name
        full_name = social_account.extra_data.get('given_name', '') + ' ' + social_account.extra_data.get('family_name', '')
        # Update lawyer's name and picture with user information
        lawyer.name = full_name
        lawyer.picture = picture_url
    except SocialAccount.DoesNotExist:
        picture_url = None

    context = {'lawyer': lawyer}
    return render(request, 'lawyer_details.html', context)



def update_notification_count(request):
    try:
        data = json.loads(request.body)
        action = data.get('action')
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Invalid JSON data'})

    if action == 'fetch':
        try:
            notification = Notification.objects.get(pk=1)
            count = notification.count
            return JsonResponse({'success': True, 'count': count})
        except Notification.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Notification not found'})

    elif action == 'decrement':
        try:
            notification = Notification.objects.get(pk=1)
            notification.count -= 1
            if notification.count < 0:
                notification.count = 0 
            notification.save()
            return JsonResponse({'success': True, 'count': notification.count})
        except Notification.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Notification not found'})

    elif action == 'zero':
        try:
            notification = Notification.objects.get(pk=1)
            notification.count = 0
            notification.save()
            return JsonResponse({'success': True, 'count': notification.count})
        except Notification.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Notification not found'})

    else:
        return JsonResponse({'success': False, 'error': 'Invalid action'})


@csrf_exempt
@require_POST
def delete_individual_chat(request):
    try:
        data = json.loads(request.body)
        chat_id = data.get('chat_id')
        ChatHistory.objects.filter(id=chat_id).delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})



@csrf_exempt
@require_POST
def delete_all_chat_history(request):
    try:
        ChatHistory.objects.all().delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@csrf_exempt
@require_POST
def delete_client(request):
    try:
        data = json.loads(request.body)
        print(data)  # Check the parsed data
        chat_id = data.get('chat_id')
        MatchmakingDetails.objects.filter(id=chat_id).delete()
        return JsonResponse({'success': True})
    except Exception as e:
        print(e)  # Print the exception to the console
        return JsonResponse({'success': False, 'error': str(e)})


@csrf_exempt
@require_POST
def delete_all_clients(request):
    try:
        MatchmakingDetails.objects.all().delete()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import CustomerRegistrationForm, LawyerRegistrationForm
from .models import Customer, Lawyer
from allauth.socialaccount.models import SocialAccount

@login_required
def edit_profile(request, user_role=None, user_identifier=None):
    if request.user.is_authenticated:
        # Determine the model based on the user_role
        if user_role.lower() == 'customer':
            user_model = Customer
            form_class = CustomerRegistrationForm
        elif user_role.lower() == 'lawyer':
            user_model = Lawyer
            form_class = LawyerRegistrationForm
        else:
            return redirect(reverse('dashboard', kwargs={'user_role': user_role, 'user_identifier': user_identifier}))

        # Fetch the user profile based on the user_identifier
        try:
            user_profile = user_model.objects.get(google_id=user_identifier)
            is_editing = True # User is editing their profile
        except user_model.DoesNotExist:
            user_profile = None # User is registering
            is_editing = False

        if request.method == 'POST':
            form = form_class(request.POST, instance=user_profile)
            if form.is_valid():
                form.save()
                return redirect(reverse('dashboard', kwargs={'user_role': user_role, 'user_identifier': user_identifier}))
        else:
            form = form_class(instance=user_profile)

        return render(request, 'register.html', {'form': form, 'is_editing': is_editing, 'role': user_role})
    else:
        return redirect('login')
