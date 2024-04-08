from django.core.mail import send_mail
from django.utils import timezone
from .models import Lawyer, Customer, ChatHistory



def calculate_similarity(customer_details, lawyer):
    # Initialize similarity score
    similarity_score = 0
    
    # Calculate similarity based on common language preferences
    customer_languages = set(customer_details.get('language_preferences', []))
    lawyer_languages = set(lawyer.language_preferences.split(','))
    language_similarity = len(customer_languages.intersection(lawyer_languages)) / len(customer_languages.union(lawyer_languages))
    similarity_score += language_similarity
    
    # Calculate similarity based on location
    if customer_details.get('location') == lawyer.location:
        similarity_score += 0.5  # Increment score if locations match
    
    # You can add more criteria for similarity calculation based on other customer details and lawyer preferences
    
    return similarity_score

def update_lawyer_page(lawyer, customer_details):
    # Create a new chat history entry for the lawyer
    ChatHistory.objects.create(
        user=lawyer.user,  # Assuming there's a User associated with the Lawyer model
        prompt=f"New client match: {customer_details['name']}",
        completion=f"Category of Law: {customer_details['category']}\nBrief Description: {customer_details['description']}"
    )
    
    # You can further update the lawyer's page based on your application's design and requirements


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

def send_match_notification_email(lawyer, customer_details):
    # Construct email content
    email_subject = "New Potential Client Match"
    email_body = f"Hi {lawyer.user.username},\n\nYou have a potential client match:\n\nName: {customer_details['name']}\nCategory of Case: {customer_details['category']}\nBrief Description: {customer_details['description']}\n\nPlease check your dashboard for more details.\n\nBest regards,\nThe LegalMatch Team"

    # Send email notification
    send_mail(email_subject, email_body, 'your_email@example.com', [lawyer.user.email])