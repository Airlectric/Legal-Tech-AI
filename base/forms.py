from django import forms
from .models import Customer, Lawyer
from .constants import legal_categories, AVAILABILITY_CHOICES, FEE_STRUCTURE_CHOICES, CLIENT_PREFERENCES_CHOICES, LANGUAGE_CHOICES, COMMUNICATION_METHOD_CHOICES, BUDGET_CHOICES

class CustomerRegistrationForm(forms.ModelForm):
    language_preferences = forms.MultipleChoiceField(choices=[(category, category) for category in LANGUAGE_CHOICES], widget=forms.CheckboxSelectMultiple)
    communication_method = forms.MultipleChoiceField(choices=[(category, category) for category in COMMUNICATION_METHOD_CHOICES], widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Customer
        fields =fields = ['communication_method', 'phone_number','budget', 'location', 'language_preferences']
        widgets = {
            'budget': forms.Select(choices=BUDGET_CHOICES),
        }


class LawyerRegistrationForm(forms.ModelForm):
    legal_specialization = forms.MultipleChoiceField(choices=[(category, category) for category in legal_categories], widget=forms.CheckboxSelectMultiple)
    language_preferences = forms.MultipleChoiceField(choices=[(category, category) for category in LANGUAGE_CHOICES], widget=forms.CheckboxSelectMultiple)
    communication_method = forms.MultipleChoiceField(choices=[(category, category) for category in COMMUNICATION_METHOD_CHOICES], widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = Lawyer
        fields =  ['legal_specialization', 'communication_method', 'phone_number','years_experience', 'location', 'language_preferences', 'availability', 'fee_structure', 'client_preferences', 'certifications']
        widgets = {
            'availability': forms.Select(choices=AVAILABILITY_CHOICES),
            'fee_structure': forms.Select(choices=FEE_STRUCTURE_CHOICES),
            'client_preferences': forms.Select(choices=CLIENT_PREFERENCES_CHOICES),
        }


