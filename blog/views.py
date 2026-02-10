from django.shortcuts import render, get_object_or_404
from django.db.models import Count, Q, Sum, Avg
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import timedelta
from blog.models import BlogPost, Category, Comment, UserProfile
from analytics.models import DailyAnalytics, CategoryAnalytics, PostAnalytics, UserEngagementMetrics
from django.contrib.auth.models import User


def index(request):
    """Homepage view"""
    context = {
        'total_posts': BlogPost.objects.filter(status='published').count(),
        'total_users': User.objects.filter(is_active=True).count(),
        'total_comments': Comment.objects.filter(is_approved=True).count(),
        'total_views': BlogPost.objects.filter(status='published').aggregate(Sum('views_count'))['views_count__sum'] or 0,
        'featured_posts': BlogPost.objects.filter(status='published').order_by('-views_count')[:4],
        'categories': Category.objects.all()[:8],
        'top_authors': User.objects.annotate(
            post_count=Count('blog_posts'),
            total_views=Sum('blog_posts__views_count')
        ).filter(post_count__gt=0).order_by('-total_views')[:3]
    }
    return render(request, 'index.html', context)


def blog_list(request):
    """Blog posts list view with pagination, search and filtering"""
    posts = BlogPost.objects.filter(status='published').select_related('author', 'category').prefetch_related('tags')
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        posts = posts.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(tags__name__icontains=search_query)
        ).distinct()
    
    # Category filter
    category_slug = request.GET.get('category', '')
    if category_slug:
        posts = posts.filter(category__slug=category_slug)
    
    # Sorting
    sort_by = request.GET.get('sort', '-published_at')
    if sort_by in ['-published_at', '-views_count', '-likes_count']:
        posts = posts.order_by(sort_by)
    
    # Pagination
    paginator = Paginator(posts, 6)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'posts': page_obj.object_list,
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
        'categories': Category.objects.annotate(post_count=Count('posts', filter=Q(posts__status='published')))
    }
    return render(request, 'blog_list.html', context)


def blog_detail(request, slug):
    """Individual blog post detail view"""
    post = get_object_or_404(BlogPost, slug=slug, status='published')
    comments = post.comments.filter(is_approved=True, parent__isnull=True).prefetch_related('replies')
    
    # Calculate engagement rate
    if post.views_count > 0:
        engagement_rate = round((post.likes_count + post.comments_count) / post.views_count * 100, 2)
    else:
        engagement_rate = 0
    
    context = {
        'post': post,
        'comments': comments,
        'engagement_rate': engagement_rate,
    }
    return render(request, 'blog_detail.html', context)


def dashboard(request):
    """Analytics dashboard view"""
    now = timezone.now().date()
    month_ago = now - timedelta(days=30)
    
    # Get daily analytics summary
    daily_analytics = DailyAnalytics.objects.filter(
        date__gte=month_ago,
        date__lte=now
    ).order_by('date')
    
    analytics_summary = {
        'total_views': daily_analytics.aggregate(Sum('total_views'))['total_views__sum'] or 0,
        'total_likes': daily_analytics.aggregate(Sum('total_likes'))['total_likes__sum'] or 0,
        'total_comments': daily_analytics.aggregate(Sum('total_comments'))['total_comments__sum'] or 0,
        'new_users': daily_analytics.aggregate(Sum('new_users'))['new_users__sum'] or 0,
        'avg_daily_active_users': daily_analytics.aggregate(Avg('active_users'))['active_users__avg'] or 0,
    }
    
    # Get category analytics
    category_analytics = CategoryAnalytics.objects.filter(
        date__gte=month_ago,
        date__lte=now
    ).values('category').annotate(
        views=Sum('views'),
        likes=Sum('likes'),
        comments=Sum('comments'),
        engagement_rate=Avg('engagement_rate')
    ).order_by('-views')
    
    # Get top posts
    top_posts = PostAnalytics.objects.order_by('-engagement_rate')[:5]
    
    # Get top users by engagement
    top_users = UserEngagementMetrics.objects.order_by('-engagement_score')[:5]
    
    context = {
        'analytics': analytics_summary,
        'category_analytics': category_analytics,
        'top_posts': top_posts,
        'top_users': top_users,
        'daily_stats': [150, 200, 180, 250, 300, 280, 350],  # Placeholder data
    }
    return render(request, 'dashboard.html', context)

