from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Avg, Sum, Q
from django.utils import timezone
from datetime import timedelta
from .models import Interaction, Deal
from .forms import InteractionForm, DealForm
from customers.models import Customer

@login_required
def interaction_list(request):
    interactions = Interaction.objects.all().order_by('-interaction_date')
    return render(request, 'interactions/interaction_list.html', {'interactions': interactions})

@login_required
def interaction_detail(request, pk):
    interaction = get_object_or_404(Interaction, pk=pk)
    return render(request, 'interactions/interaction_detail.html', {'interaction': interaction})

@login_required
def interaction_create(request, customer_id=None):
    customer = None
    if customer_id:
        customer = get_object_or_404(Customer, pk=customer_id)
    
    if request.method == 'POST':
        form = InteractionForm(request.POST)
        if form.is_valid():
            interaction = form.save(commit=False)
            interaction.created_by = request.user
            interaction.save()
            messages.success(request, 'Interaction recorded successfully!')
            return redirect('interactions:interaction_detail', pk=interaction.pk)
    else:
        initial = {}
        if customer:
            initial['customer'] = customer
        form = InteractionForm(initial=initial)
    
    return render(request, 'interactions/interaction_form.html', {
        'form': form,
        'customer': customer
    })

@login_required
def interaction_update(request, pk):
    interaction = get_object_or_404(Interaction, pk=pk)
    if request.method == 'POST':
        form = InteractionForm(request.POST, instance=interaction)
        if form.is_valid():
            form.save()
            messages.success(request, 'Interaction updated successfully!')
            return redirect('interactions:interaction_detail', pk=interaction.pk)
    else:
        form = InteractionForm(instance=interaction)
    return render(request, 'interactions/interaction_form.html', {'form': form})

@login_required
def interaction_delete(request, pk):
    interaction = get_object_or_404(Interaction, pk=pk)
    if request.method == 'POST':
        interaction.delete()
        messages.success(request, 'Interaction deleted successfully!')
        return redirect('interactions:interaction_list')
    return render(request, 'interactions/interaction_confirm_delete.html', {'interaction': interaction})

@login_required
def deal_list(request):
    deals = Deal.objects.all().order_by('-created_at')
    return render(request, 'interactions/deal_list.html', {'deals': deals})

@login_required
def deal_detail(request, pk):
    deal = get_object_or_404(Deal, pk=pk)
    return render(request, 'interactions/deal_detail.html', {'deal': deal})

@login_required
def deal_create(request, customer_id=None):
    customer = None
    if customer_id:
        customer = get_object_or_404(Customer, pk=customer_id)
    
    if request.method == 'POST':
        form = DealForm(request.POST)
        if form.is_valid():
            deal = form.save(commit=False)
            deal.created_by = request.user
            deal.save()
            messages.success(request, 'Deal created successfully!')
            return redirect('interactions:deal_detail', pk=deal.pk)
    else:
        initial = {}
        if customer:
            initial['customer'] = customer
        form = DealForm(initial=initial)
    
    return render(request, 'interactions/deal_form.html', {
        'form': form,
        'customer': customer
    })

@login_required
def deal_update(request, pk):
    deal = get_object_or_404(Deal, pk=pk)
    if request.method == 'POST':
        form = DealForm(request.POST, instance=deal)
        if form.is_valid():
            form.save()
            messages.success(request, 'Deal updated successfully!')
            return redirect('interactions:deal_detail', pk=deal.pk)
    else:
        form = DealForm(instance=deal)
    return render(request, 'interactions/deal_form.html', {'form': form})

@login_required
def deal_delete(request, pk):
    deal = get_object_or_404(Deal, pk=pk)
    if request.method == 'POST':
        deal.delete()
        messages.success(request, 'Deal deleted successfully!')
        return redirect('interactions:deal_list')
    return render(request, 'interactions/deal_confirm_delete.html', {'deal': deal})


@login_required
def dashboard(request):
    try:
        # Your existing dashboard code
        total_customers = Customer.objects.count()
        total_interactions = Interaction.objects.count()
        total_deals = Deal.objects.count()
        total_deal_value = Deal.objects.aggregate(Sum('value'))['value__sum'] or 0
        recent_interactions = Interaction.objects.all().order_by('-interaction_date')[:10]
        recent_deals = Deal.objects.all().order_by('-created_at')[:10]
        deal_status_counts = Deal.objects.values('status').annotate(count=Count('id'))
        
        context = {
            'total_customers': total_customers,
            'total_interactions': total_interactions,
            'total_deals': total_deals,
            'total_deal_value': total_deal_value,
            'recent_interactions': recent_interactions,
            'recent_deals': recent_deals,
            'deal_status_counts': deal_status_counts,
            'today': timezone.now().date(),
        }
    except Exception as e:
        # If there's an error, return empty data
        print(f"Dashboard error: {e}")
        context = {
            'total_customers': 0,
            'total_interactions': 0,
            'total_deals': 0,
            'total_deal_value': 0,
            'recent_interactions': [],
            'recent_deals': [],
            'deal_status_counts': [],
            'today': timezone.now().date(),
        }
    
    return render(request, 'interactions/dashboard.html', context)

@login_required
def interaction_reports(request):
    # Filter parameters
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    interaction_type = request.GET.get('interaction_type')
    
    interactions = Interaction.objects.all()
    
    if date_from:
        interactions = interactions.filter(interaction_date__gte=date_from)
    if date_to:
        interactions = interactions.filter(interaction_date__lte=date_to)
    if interaction_type:
        interactions = interactions.filter(interaction_type=interaction_type)
    
    # Statistics - Calculate these in the view, not in the template
    interaction_by_type = interactions.values('interaction_type').annotate(count=Count('id'))
    interactions_by_user = interactions.values('created_by__username').annotate(count=Count('id'))
    
    # Calculate additional statistics
    unique_customers_count = interactions.values('customer').distinct().count()
    unique_users_count = interactions.values('created_by').distinct().count()
    
    # This month count (you might want to implement this based on your needs)
    from datetime import datetime
    this_month_count = interactions.filter(
        interaction_date__month=datetime.now().month,
        interaction_date__year=datetime.now().year
    ).count()
    
    context = {
        'interactions': interactions,
        'interaction_by_type': interaction_by_type,
        'interactions_by_user': interactions_by_user,
        'unique_customers_count': unique_customers_count,
        'unique_users_count': unique_users_count,
        'this_month_count': this_month_count,
        'filters': {
            'date_from': date_from,
            'date_to': date_to,
            'interaction_type': interaction_type,
        }
    }
    return render(request, 'interactions/interaction_reports.html', context)

@login_required
def deal_reports(request):
    # Filter parameters
    status = request.GET.get('status')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    deals = Deal.objects.all()
    
    if status:
        deals = deals.filter(status=status)
    if date_from:
        deals = deals.filter(created_at__gte=date_from)
    if date_to:
        deals = deals.filter(created_at__lte=date_to)
    
    # Statistics
    deal_by_status = deals.values('status').annotate(
        count=Count('id'),
        total_value=Sum('value')
    )
    deals_by_user = deals.values('created_by__username').annotate(
        count=Count('id'),
        total_value=Sum('value')
    )
    
    # Calculate statistics
    total_value = deals.aggregate(Sum('value'))['value__sum'] or 0
    avg_deal_size = deals.aggregate(Avg('value'))['value__avg'] or 0
    
    # Calculate win rate
    won_deals = deals.filter(status='won').count()
    total_deals = deals.count()
    win_rate = (won_deals / total_deals * 100) if total_deals > 0 else 0
    
    context = {
        'deals': deals,
        'deal_by_status': deal_by_status,
        'deals_by_user': deals_by_user,
        'total_value': total_value,
        'avg_deal_size': avg_deal_size,
        'win_rate': win_rate,
        'filters': {
            'status': status,
            'date_from': date_from,
            'date_to': date_to,
        }
    }
    return render(request, 'interactions/deal_reports.html', context)