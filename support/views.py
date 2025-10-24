from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
import json
from .models import Ticket, TicketActivity, KnowledgeBaseArticle

@login_required
def support_dashboard(request):
    """Support Dashboard View"""
    tickets = Ticket.objects.all().order_by('-created_at')
    open_tickets = tickets.filter(status__in=['open', 'in_progress'])
    high_priority_tickets = open_tickets.filter(priority__in=['high', 'urgent'])
    
    # Calculate resolved today
    today = timezone.now().date()
    resolved_today = Ticket.objects.filter(
        status='resolved',
        resolved_at__date=today
    ).count()
    
    # Knowledge base stats
    kb_articles_count = KnowledgeBaseArticle.objects.filter(is_published=True).count()
    most_viewed_article = KnowledgeBaseArticle.objects.filter(
        is_published=True
    ).order_by('-view_count').first()
    
    context = {
        'total_tickets': tickets.count(),
        'open_tickets': open_tickets.count(),
        'high_priority_tickets': high_priority_tickets.count(),
        'resolved_today': resolved_today,
        'recent_tickets': tickets[:10],
        'kb_articles_count': kb_articles_count,
        'most_viewed_article': most_viewed_article,
    }
    return render(request, 'support/dashboard.html', context)

@login_required
def tickets_list(request):
    """List all support tickets with filtering"""
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    search_query = request.GET.get('q', '')
    
    tickets = Ticket.objects.all().order_by('-created_at')
    
    # Apply filters
    if status_filter:
        tickets = tickets.filter(status=status_filter)
    if priority_filter:
        tickets = tickets.filter(priority=priority_filter)
    if search_query:
        tickets = tickets.filter(
            Q(ticket_number__icontains=search_query) |
            Q(subject__icontains=search_query) |
            Q(customer_name__icontains=search_query) |
            Q(customer_email__icontains=search_query)
        )
    
    context = {
        'tickets': tickets,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'search_query': search_query,
    }
    return render(request, 'support/tickets_list.html', context)

@login_required
def ticket_create(request):
    """Create a new support ticket"""
    if request.method == 'POST':
        try:
            ticket = Ticket.objects.create(
                subject=request.POST.get('subject'),
                description=request.POST.get('description'),
                customer_email=request.POST.get('customer_email'),
                customer_name=request.POST.get('customer_name'),
                crm_contact_id=request.POST.get('crm_contact_id', ''),
                priority=request.POST.get('priority', 'medium'),
                assigned_agent=request.user if request.POST.get('assign_to_me') else None
            )
            
            # Log creation activity
            TicketActivity.objects.create(
                ticket=ticket,
                user=request.user,
                activity_type='created',
                description=f'Ticket created by {request.user.get_full_name()}'
            )
            
            messages.success(request, f'Ticket {ticket.ticket_number} created successfully!')
            return redirect('support:ticket_detail', ticket_id=ticket.id)
            
        except Exception as e:
            messages.error(request, f'Error creating ticket: {str(e)}')
    
    return render(request, 'support/ticket_create.html')

@login_required
def ticket_detail(request, ticket_id):
    """View ticket details and activities"""
    ticket = get_object_or_404(Ticket, id=ticket_id)
    activities = TicketActivity.objects.filter(ticket=ticket).order_by('created_at')
    
    context = {
        'ticket': ticket,
        'activities': activities,
    }
    return render(request, 'support/ticket_detail.html', context)

@login_required
def knowledge_base(request):
    """Knowledge base article list"""
    category_filter = request.GET.get('category', '')
    search_query = request.GET.get('q', '')
    
    articles = KnowledgeBaseArticle.objects.filter(is_published=True)
    
    if category_filter:
        articles = articles.filter(category=category_filter)
    
    if search_query:
        articles = articles.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(category__icontains=search_query)
        )
    
    # Get categories for filter
    categories = KnowledgeBaseArticle.objects.filter(
        is_published=True
    ).values_list('category', flat=True).distinct()
    
    context = {
        'articles': articles,
        'categories': categories,
        'category_filter': category_filter,
        'search_query': search_query,
    }
    return render(request, 'support/knowledge_base.html', context)

@login_required
def article_create(request):
    """Create knowledge base article"""
    if request.method == 'POST':
        try:
            article = KnowledgeBaseArticle.objects.create(
                title=request.POST.get('title'),
                content=request.POST.get('content'),
                category=request.POST.get('category'),
                is_published=request.POST.get('is_published') == 'on',
                created_by=request.user
            )
            messages.success(request, 'Article created successfully!')
            return redirect('support:article_detail', article_id=article.id)
        except Exception as e:
            messages.error(request, f'Error creating article: {str(e)}')
    
    return render(request, 'support/article_create.html')

@login_required
def article_detail(request, article_id):
    """View knowledge base article details"""
    article = get_object_or_404(KnowledgeBaseArticle, id=article_id)
    
    # Increment view count
    if article.is_published:
        article.view_count += 1
        article.save(update_fields=['view_count'])
    
    # Get related articles
    related_articles = KnowledgeBaseArticle.objects.filter(
        category=article.category,
        is_published=True
    ).exclude(id=article.id)[:5]
    
    context = {
        'article': article,
        'related_articles': related_articles,
    }
    return render(request, 'support/article_detail.html', context)

# API Views
@csrf_exempt
@require_GET
def customer_profile(request, crm_contact_id):
    """API endpoint to get customer profile data"""
    # This would integrate with your CRM - for now return mock data
    customer_data = {
        'crm_info': {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john.doe@example.com',
            'company': 'Example Corp'
        },
        'purchase_history': [],
        'support_tickets': []
    }
    
    # Get actual tickets for this customer
    tickets = Ticket.objects.filter(crm_contact_id=crm_contact_id)
    customer_data['support_tickets'] = [
        {
            'ticket_number': ticket.ticket_number,
            'subject': ticket.subject,
            'status': ticket.status,
            'created_at': ticket.created_at.isoformat()
        } for ticket in tickets
    ]
    
    return JsonResponse(customer_data)

@csrf_exempt
@require_POST
def create_ticket(request):
    """API endpoint to create ticket (for external integrations)"""
    try:
        data = json.loads(request.body)
        
        ticket = Ticket.objects.create(
            subject=data['subject'],
            description=data['description'],
            customer_email=data['email'],
            customer_name=data.get('name', ''),
            crm_contact_id=data.get('crm_contact_id', ''),
            priority=data.get('priority', 'medium')
        )
        
        return JsonResponse({
            'success': True,
            'ticket_number': ticket.ticket_number,
            'ticket_id': ticket.id
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@require_GET
def knowledge_base_search(request):
    """API endpoint for knowledge base search"""
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    
    articles = KnowledgeBaseArticle.objects.filter(is_published=True)
    
    if query:
        articles = articles.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(category__icontains=query)
        )
    
    if category:
        articles = articles.filter(category=category)
    
    results = [
        {
            'id': article.id,
            'title': article.title,
            'category': article.category,
            'excerpt': article.content[:200] + '...' if len(article.content) > 200 else article.content,
            'view_count': article.view_count
        } for article in articles
    ]
    
    return JsonResponse({'results': results})

@csrf_exempt
@require_POST
def add_ticket_note(request, ticket_id):
    """API endpoint to add note to ticket"""
    try:
        data = json.loads(request.body)
        ticket = get_object_or_404(Ticket, id=ticket_id)
        
        activity = TicketActivity.objects.create(
            ticket=ticket,
            user=request.user,
            activity_type='note',
            description=data.get('note', '')
        )
        
        # Update ticket updated_at
        ticket.updated_at = timezone.now()
        ticket.save(update_fields=['updated_at'])
        
        return JsonResponse({
            'success': True,
            'activity_id': activity.id,
            'created_at': activity.created_at.isoformat()
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@csrf_exempt
@require_POST
def update_ticket_status(request, ticket_id):
    """API endpoint to update ticket status"""
    try:
        data = json.loads(request.body)
        ticket = get_object_or_404(Ticket, id=ticket_id)
        
        old_status = ticket.status
        new_status = data.get('status')
        
        if new_status in dict(Ticket.STATUS_CHOICES):
            ticket.status = new_status
            
            # Set resolved_at if status is resolved
            if new_status == 'resolved' and not ticket.resolved_at:
                ticket.resolved_at = timezone.now()
            
            ticket.save()
            
            # Log status change activity
            TicketActivity.objects.create(
                ticket=ticket,
                user=request.user,
                activity_type='status_change',
                description=f'Status changed from {old_status} to {new_status} by {request.user.get_full_name()}'
            )
            
            return JsonResponse({
                'success': True,
                'new_status': new_status,
                'status_display': ticket.get_status_display()
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Invalid status'
            }, status=400)
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)
        
from rest_framework.permissions import AllowAny   
from rest_framework.decorators import api_view
@api_view(['GET'])
def api_tickets(request):
    """API endpoint to get all support tickets"""
    tickets = Ticket.objects.all().order_by('-created_at')
    tickets_data = [
        {
            'id': ticket.id,
            'ticket_number': ticket.ticket_number,
            'subject': ticket.subject,
            'status': ticket.status,
            'priority': ticket.priority,
            'customer_name': ticket.customer_name,
            'customer_email': ticket.customer_email,
            'crm_contact_id': ticket.crm_contact_id,
            'assigned_agent': ticket.assigned_agent.username if ticket.assigned_agent else None,
            'created_at': ticket.created_at.isoformat(),
        }
        for ticket in tickets
    ]
    return JsonResponse({'tickets': tickets_data, 'count': len(tickets_data)})

@api_view(['GET'])
def api_articles(request):
    """API endpoint to get knowledge base articles"""
    articles = KnowledgeBaseArticle.objects.filter(is_published=True)
    articles_data = [
        {
            'id': article.id,
            'title': article.title,
            'category': article.category,
            'content': article.content[:200] + '...' if len(article.content) > 200 else article.content,
            'view_count': article.view_count,
            'created_by': article.created_by.username,
            'created_at': article.created_at.isoformat(),
        }
        for article in articles
    ]
    return JsonResponse({'articles': articles_data, 'count': len(articles_data)})