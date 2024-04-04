from django.db import models

# Create your models here.
from django.db import models

class User(models.Model):
    communication_method = models.CharField(max_length=50)
    accessibility_needs = models.TextField()
    ability_to_pay = models.CharField(max_length=50)
    case_history = models.TextField()

class Lawyer(models.Model):
    legal_specialization = models.CharField(max_length=50)
    years_experience = models.IntegerField()
    availability = models.TextField()
    fee_structure = models.CharField(max_length=100)
    client_preferences = models.CharField(max_length=100)
    certifications = models.CharField(max_length=100)
