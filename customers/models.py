from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.validators import EmailValidator
import uuid

class Customer(models.Model):
    CUSTOMER_TYPES = (
        ('lead', 'Lead'),
        ('prospect', 'Prospect'),
        ('active', 'Active Customer'),
        ('inactive', 'Inactive Customer'),
        ('vip', 'VIP Customer'),
    )
    
    INDUSTRY_CHOICES = (
        ('technology', 'Technology'),
        ('healthcare', 'Healthcare'),
        ('finance', 'Finance'),
        ('education', 'Education'),
        ('retail', 'Retail'),
        ('manufacturing', 'Manufacturing'),
        ('other', 'Other'),
    )
    
    SOURCE_CHOICES = (
        ('website', 'Website'),
        ('referral', 'Referral'),
        ('social_media', 'Social Media'),
        ('cold_call', 'Cold Call'),
        ('event', 'Event'),
        ('partner', 'Partner'),
        ('other', 'Other'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    email = models.EmailField(validators=[EmailValidator()])
    phone = models.CharField(max_length=20, blank=True)
    company = models.CharField(max_length=100, blank=True)
    industry = models.CharField(max_length=50, choices=INDUSTRY_CHOICES, blank=True)
    website = models.URLField(blank=True)
    address = models.TextField(blank=True)
    customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPES, default='lead')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='website')
    tags = models.CharField(max_length=200, blank=True, help_text="Comma-separated tags")
    
    # Relationship fields
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_customers')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_customers')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_contacted = models.DateTimeField(null=True, blank=True)
    
    # Status fields
    is_archived = models.BooleanField(default=False)
    notes = models.TextField(blank=True, help_text="Internal notes about the customer")
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'
        indexes = [
            models.Index(fields=['customer_type']),
            models.Index(fields=['industry']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.company})" if self.company else self.name
    
    def get_absolute_url(self):
        return reverse('customer_detail', kwargs={'pk': self.pk})
    
    def get_tags_list(self):
        return [tag.strip() for tag in self.tags.split(',')] if self.tags else []
    
    @property
    def interaction_count(self):
        return self.interactions.count()
    
    @property
    def deal_count(self):
        return self.deal_set.count()

class ContactPerson(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='contacts')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    position = models.CharField(max_length=100)
    department = models.CharField(max_length=100, blank=True)
    is_primary = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-is_primary', 'name']
        verbose_name_plural = 'Contact People'
    
    def __str__(self):
        return f"{self.name} - {self.position}"

class CustomerNote(models.Model):
    PRIORITY_CHOICES = (
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    )
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='customer_notes')
    title = models.CharField(max_length=200)
    content = models.TextField()
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_important = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.customer.name}"