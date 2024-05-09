from django.db import models
from django.contrib.auth.models import User
from allauth.socialaccount.models import SocialAccount
from django.core.validators import RegexValidator
from .constants import legal_categories, AVAILABILITY_CHOICES, FEE_STRUCTURE_CHOICES, CLIENT_PREFERENCES_CHOICES, LANGUAGE_CHOICES, COMMUNICATION_METHOD_CHOICES, BUDGET_CHOICES

class Customer(models.Model):
    google_id = models.CharField(max_length=255, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    communication_method = models.TextField()
    phone_number = models.CharField(
        max_length=15,  
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',  
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
        ]
    )
    budget = models.CharField(max_length=50, choices=BUDGET_CHOICES, null=True)
    location = models.CharField(max_length=100)  
    language_preferences = models.TextField()
    registration_complete = models.BooleanField(default=False)
    social_account = models.OneToOneField(SocialAccount, on_delete=models.CASCADE, blank=True, null=True, related_name='customer_social_account')

    def __str__(self):
        return f"Customer: {self.email or self.google_id}"

class Lawyer(models.Model):
    google_id = models.CharField(max_length=255, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    legal_specialization = models.TextField()
    communication_method = models.TextField()
    phone_number = models.CharField(
        max_length=15,  # Adjust the max_length as needed
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',  # Customize the regex as needed
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
        ]
    )
    years_experience = models.IntegerField()
    location = models.CharField(max_length=100)  
    language_preferences = models.TextField()
    availability = models.CharField(max_length=100, choices=AVAILABILITY_CHOICES)
    fee_structure = models.CharField(max_length=100, choices=FEE_STRUCTURE_CHOICES)
    client_preferences = models.CharField(max_length=100, choices=CLIENT_PREFERENCES_CHOICES)
    certifications = models.CharField(max_length=100)
    registration_complete = models.BooleanField(default=False)
    social_account = models.OneToOneField(SocialAccount, on_delete=models.CASCADE, blank=True, null=True, related_name='lawyer_social_account')

    def __str__(self):
        return f"Lawyer: {self.email or self.google_id}"


class ChatHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    prompt = models.TextField()
    completion = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Chat History for User ID: {self.user.id}"


class MatchmakingDetails(models.Model):
    lawyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='matchmaking_details')
    customer_name = models.CharField(max_length=255)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=15, default='')
    customer_pic = models.URLField()
    prompt = models.TextField()
    completion = models.TextField()
    communication_method = models.TextField()
    budget = models.CharField(max_length=50)
    location = models.CharField(max_length=100)
    language_preferences = models.TextField()

    def __str__(self):
        return f"Matchmaking Profile for Lawyer ID: {self.lawyer.id}"



class Notification(models.Model):
    count = models.IntegerField(default=0)



