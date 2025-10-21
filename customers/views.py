from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from .models import Customer, ContactPerson, CustomerNote
from .forms import CustomerForm, ContactPersonForm, CustomerNoteForm, CustomerFilterForm

@login_required
def customer_list(request):
    # Get filter parameters
    form = CustomerFilterForm(request.GET)
    customers = Customer.objects.filter(is_archived=False)
    
    # Apply filters
    if form.is_valid():
        customer_type = form.cleaned_data.get('customer_type')
        industry = form.cleaned_data.get('industry')
        source = form.cleaned_data.get('source')
        assigned_to = form.cleaned_data.get('assigned_to')
        search = form.cleaned_data.get('search')
        
        if customer_type:
            customers = customers.filter(customer_type=customer_type)
        if industry:
            customers = customers.filter(industry=industry)
        if source:
            customers = customers.filter(source=source)
        if assigned_to:
            customers = customers.filter(assigned_to=assigned_to)
        if search:
            customers = customers.filter(
                Q(name__icontains=search) |
                Q(email__icontains=search) |
                Q(company__icontains=search) |
                Q(tags__icontains=search)
            )
    
    # Ordering
    order_by = request.GET.get('order_by', '-created_at')
    if order_by in ['name', 'company', 'created_at', 'last_contacted']:
        customers = customers.order_by(order_by)
    
    # Pagination
    paginator = Paginator(customers, 25)  # 25 customers per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics for dashboard
    total_customers = customers.count()
    customers_by_type = customers.values('customer_type').annotate(count=Count('id'))
    
    context = {
        'page_obj': page_obj,
        'form': form,
        'total_customers': total_customers,
        'customers_by_type': customers_by_type,
        'order_by': order_by,
    }
    return render(request, 'customers/customer_list.html', context)

@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    contacts = customer.contacts.all()
    notes = customer.customer_notes.all().order_by('-created_at')
    interactions = customer.interactions.all().order_by('-interaction_date')[:5]
    deals = customer.deal_set.all().order_by('-created_at')[:5]
    
    # Forms
    contact_form = ContactPersonForm()
    note_form = CustomerNoteForm()
    
    if request.method == 'POST':
        if 'add_contact' in request.POST:
            contact_form = ContactPersonForm(request.POST)
            if contact_form.is_valid():
                contact = contact_form.save(commit=False)
                contact.customer = customer
                contact.save()
                messages.success(request, 'Contact person added successfully!')
                return redirect('customer_detail', pk=customer.pk)
        
        elif 'add_note' in request.POST:
            note_form = CustomerNoteForm(request.POST)
            if note_form.is_valid():
                note = note_form.save(commit=False)
                note.customer = customer
                note.created_by = request.user
                note.save()
                messages.success(request, 'Note added successfully!')
                return redirect('customer_detail', pk=customer.pk)
    
    context = {
        'customer': customer,
        'contacts': contacts,
        'notes': notes,
        'interactions': interactions,
        'deals': deals,
        'contact_form': contact_form,
        'note_form': note_form,
    }
    return render(request, 'customers/customer_detail.html', context)

@login_required
def customer_create(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save(commit=False)
            customer.created_by = request.user
            customer.save()
            messages.success(request, f'Customer {customer.name} created successfully!')
            return redirect('customers:customer_detail', pk=customer.pk)
    else:
        form = CustomerForm()
    
    return render(request, 'customers/customer_form.html', {'form': form})

@login_required
def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, f'Customer {customer.name} updated successfully!')
            return redirect('customer_detail', pk=customer.pk)
    else:
        form = CustomerForm(instance=customer)
    
    return render(request, 'customers/customer_form.html', {'form': form})

@login_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.is_archived = True
        customer.save()
        messages.success(request, f'Customer {customer.name} archived successfully!')
        return redirect('customer_list')
    
    return render(request, 'customers/customer_confirm_delete.html', {'customer': customer})

@login_required
def customer_dashboard(request):
    # Customer statistics
    total_customers = Customer.objects.filter(is_archived=False).count()
    customers_by_type = Customer.objects.filter(is_archived=False).values('customer_type').annotate(count=Count('id'))
    customers_by_industry = Customer.objects.filter(is_archived=False).values('industry').annotate(count=Count('id'))
    
    # Recent customers
    recent_customers = Customer.objects.filter(is_archived=False).order_by('-created_at')[:10]
    
    # Customers needing follow-up (not contacted in last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    needs_follow_up = Customer.objects.filter(
        is_archived=False,
        last_contacted__lt=thirty_days_ago
    ) | Customer.objects.filter(
        is_archived=False,
        last_contacted__isnull=True
    )
    
    context = {
        'total_customers': total_customers,
        'customers_by_type': customers_by_type,
        'customers_by_industry': customers_by_industry,
        'recent_customers': recent_customers,
        'needs_follow_up': needs_follow_up,
    }
    return render(request, 'customers/customer_dashboard.html', context)

@login_required
def update_last_contacted(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.last_contacted = timezone.now()
        customer.save()
        messages.success(request, f'Last contacted date updated for {customer.name}')
    
    return redirect('customer_detail', pk=customer.pk)

# AJAX views for dynamic functionality
@login_required
def get_customer_stats(request):
    stats = {
        'total': Customer.objects.filter(is_archived=False).count(),
        'leads': Customer.objects.filter(customer_type='lead', is_archived=False).count(),
        'active': Customer.objects.filter(customer_type='active', is_archived=False).count(),
        'vip': Customer.objects.filter(customer_type='vip', is_archived=False).count(),
    }
    return JsonResponse(stats)