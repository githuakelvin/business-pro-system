from django import forms
from .models import Interaction, Deal

class InteractionForm(forms.ModelForm):
    class Meta:
        model = Interaction
        fields = ['customer', 'interaction_type', 'subject', 'notes', 'interaction_date']
        widgets = {
            'interaction_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'rows': 4}),
        }

class DealForm(forms.ModelForm):
    class Meta:
        model = Deal
        fields = ['customer', 'title', 'value', 'status', 'expected_close_date']
        widgets = {
            'expected_close_date': forms.DateInput(attrs={'type': 'date'}),
        }