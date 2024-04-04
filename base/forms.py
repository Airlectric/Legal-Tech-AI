from django import forms
from .models import User, Lawyer

class UserRegistrationForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['communication_method', 'accessibility_needs', 'ability_to_pay', 'case_history']

class LawyerRegistrationForm(forms.ModelForm):
    class Meta:
        model = Lawyer
        fields = ['legal_specialization', 'years_experience', 'availability', 'fee_structure', 'client_preferences', 'certifications']
