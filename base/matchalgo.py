from django.core.mail import send_mail
from django.utils import timezone
from .models import Lawyer, Customer, MatchmakingDetails
import logging
from allauth.socialaccount.models import SocialAccount
from legalTech.settings import EMAIL_HOST_USER
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags



def calculate_similarity(customer_details, lawyer):
    # Initialize similarity score
    similarity_score = 0
    
    # Retrieve language preferences from customer and lawyer
    customer_languages = customer_details.get('language_preferences')
    lawyer_languages = lawyer.language_preferences
    
    # Check if any language from customer matches any language from lawyer
    if any(language in lawyer_languages for language in customer_languages):
        similarity_score += 0.5  # Increment score if there's a match
    
    # Calculate similarity based on communication method
    if customer_details.get('communication_method') == lawyer.communication_method:
        similarity_score += 0.5  # Increment score if communication methods match
    
    # Calculate similarity based on location
    if customer_details.get('location') == lawyer.location:
        similarity_score += 0.5  # Increment score if locations match
    
    # You can add more criteria for similarity calculation based on other customer details and lawyer preferences
    
    return similarity_score


# Define a logger
logger = logging.getLogger(__name__)

def update_lawyer_page(lawyer_uid, customer_details):
    try:
        # Retrieve the SocialAccount object associated with the Google UID
        social_account = SocialAccount.objects.get(uid=lawyer_uid, provider='google')
        
        # Extract the associated User object
        user = social_account.user

        # Create a new matchmaking details entry for the lawyer
        MatchmakingDetails.objects.create(
            lawyer=user,
            customer_name=customer_details['customer_name'],
            customer_email=customer_details['customer_email'],
            customer_phone=customer_details['phone_number'],
            customer_pic=customer_details['customer_pic'],
            prompt=customer_details['prompt'],
            completion=customer_details['completion'],
            communication_method=customer_details['communication_method'],
            budget=customer_details['budget'],
            location=customer_details['location'],
            language_preferences=customer_details['language_preferences'],
        )
        

    except SocialAccount.DoesNotExist:
        # Handle case where SocialAccount does not exist for the lawyer
        logger.error("SocialAccount does not exist for the lawyer with UID %s", lawyer_uid)
    except Exception as e:
        # Log any other exceptions that occur
        logger.error("An error occurred while updating lawyer page: %s", str(e))


# def send_match_notification_email(lawyer, customer_details):
#     # Construct email content
#     email_subject = "New Potential Client Match"
#     email_body = f"Hi {lawyer.email},\n\nYou have a potential client match:\n\nName: {customer_details['name']}\nCategory of Case: {customer_details['category']}\nBrief Description: {customer_details['description']}\n\nPlease check your dashboard for more details.\n\nBest regards,\nThe LegalMatch Team"

#     # Send email notification
#     send_mail(email_subject, email_body, 'your_email@example.com', [lawyer.email])



def get_matched_customers(lawyer):
    # Get matched customers based on lawyer's specialization and current time
    current_time = timezone.now().strftime("%A, %H:%M")  # Example: Monday, 10:00
    matched_customers = []

    # Iterate over chat history to find matched customers
    for chat_entry in ChatHistory.objects.all():
        # Extract customer details from chat history
        customer_details = extract_customer_details(chat_entry)
        
        # Matchmaking algorithm: Example implementation
        if lawyer.legal_specialization in customer_details['category']:
            calculate_similarity(customer_details, lawyer)
            matched_customers.append(customer_details)
            # You can send email notifications to the lawyer here if needed
            send_match_notification_email(lawyer, customer_details)

    return matched_customers


def extract_customer_details(chat_entry):
    # Extract customer details from chat history entry
    customer_details = {
        'name': chat_entry.user.username,  # Assuming user has a username
        'category': chat_entry.completion.split('\n')[0].split(': ')[1],  # Assuming completion format: "Category of Law: {category}"
        'description': chat_entry.completion.split('\n')[1].split(': ')[1],  # Assuming completion format: "Brief Description: {description}"
        # You may include other details here based on your ChatHistory model structure
    }
    return customer_details



def send_match_notification_email(lawyer_uid, customer_details):
    try:
        # Retrieve the SocialAccount object associated with the Google UID
        social_account = SocialAccount.objects.get(uid=lawyer_uid, provider='google')
        
        # Extract the associated User object
        user = social_account.user
        
        # Construct email subject
        email_subject = "New Potential Client Match"
        
        # Render HTML content for email body
        email_html_message = render_to_string('match_notification.html', {
            'user': user,
            'customer_name': customer_details['customer_name'],
            'category': customer_details['category'],
            'prompt': customer_details['prompt'],
            'completion_text': customer_details['completion'],
        })
        
        # Strip HTML tags for plain text version of email
        email_plain_message = strip_tags(email_html_message)
        
        # Send email notification
        msg = EmailMultiAlternatives(email_subject, email_plain_message, 'legaltechai8@gmail.com', [user.email])
        msg.attach_alternative(email_html_message, "text/html")
        msg.send()
        
    except SocialAccount.DoesNotExist:
        # Handle case where SocialAccount does not exist for the lawyer
        pass


