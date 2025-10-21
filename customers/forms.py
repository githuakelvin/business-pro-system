from django import forms
from .models import Customer, ContactPerson, CustomerNote
from django.contrib.auth.models import User

class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            'name', 'email', 'phone', 'company', 'industry', 
            'website', 'address', 'customer_type', 'source', 
            'tags', 'assigned_to', 'notes', 'last_contacted'
        ]
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
            'last_contacted': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'tags': forms.TextInput(attrs={'placeholder': 'tag1, tag2, tag3'}),
        }
        help_texts = {
            'tags': 'Enter comma-separated tags for easy filtering',
        }

class ContactPersonForm(forms.ModelForm):
    class Meta:
        model = ContactPerson
        fields = ['name', 'email', 'phone', 'position', 'department', 'is_primary', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

class CustomerNoteForm(forms.ModelForm):
    class Meta:
        model = CustomerNote
        fields = ['title', 'content', 'priority', 'is_important']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter detailed notes about the customer...'}),
        }

class CustomerFilterForm(forms.Form):
    customer_type = forms.ChoiceField(
        choices=[('', 'All Types')] + list(Customer.CUSTOMER_TYPES),
        required=False
    )
    industry = forms.ChoiceField(
        choices=[('', 'All Industries')] + list(Customer.INDUSTRY_CHOICES),
        required=False
    )
    source = forms.ChoiceField(
        choices=[('', 'All Sources')] + list(Customer.SOURCE_CHOICES),
        required=False
    )
    assigned_to = forms.ModelChoiceField(
        queryset=User.objects.filter(is_active=True),
        required=False,
        empty_label="All Team Members"
    )
    search = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Search customers...'}))