from django.db import models
from allauth.socialaccount.models import SocialAccount

class Customer(models.Model):
    google_id = models.CharField(max_length=255, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    communication_method = models.CharField(max_length=50)
    accessibility_needs = models.TextField()
    ability_to_pay = models.CharField(max_length=50)
    case_history = models.TextField()
    registration_complete = models.BooleanField(default=False)
    social_account = models.OneToOneField(SocialAccount, on_delete=models.CASCADE, blank=True, null=True, related_name='customer_social_account')


class Lawyer(models.Model):
    google_id = models.CharField(max_length=255, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    legal_specialization = models.CharField(max_length=50)
    years_experience = models.IntegerField()
    availability = models.TextField()
    fee_structure = models.CharField(max_length=100)
    client_preferences = models.CharField(max_length=100)
    certifications = models.CharField(max_length=100)
    registration_complete = models.BooleanField(default=False)
    social_account = models.OneToOneField(SocialAccount, on_delete=models.CASCADE, blank=True, null=True, related_name='lawyer_social_account')

