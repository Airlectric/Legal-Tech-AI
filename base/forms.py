from django import forms
from .models import Customer, Lawyer

class CustomerRegistrationForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['communication_method', 'accessibility_needs', 'ability_to_pay', 'case_history']

class LawyerRegistrationForm(forms.ModelForm):
    class Meta:
        model = Lawyer
        fields = ['legal_specialization', 'years_experience', 'availability', 'fee_structure', 'client_preferences', 'certifications']
