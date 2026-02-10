from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.db.models import Count, Q, F, Sum, Avg
from django.utils import timezone
from datetime import timedelta
from blog.recommendations import RecommendationEngine

from blog.models import (
    BlogPost, Comment, UserInteraction, ActivityLog, 
    Category, Tag, UserProfile, UserRecommendation
)
from analytics.models import (
    DailyAnalytics, CategoryAnalytics, PostAnalytics,
    UserEngagementMetrics
)
from django.contrib.auth.models import User

from .serializers import (
    BlogPostSerializer, BlogPostListSerializer, CommentSerializer,
    UserInteractionSerializer, ActivityLogSerializer, CategorySerializer,
    TagSerializer, UserSerializer, UserProfileSerializer,
    DailyAnalyticsSerializer, CategoryAnalyticsSerializer,
    PostAnalyticsSerializer, UserEngagementMetricsSerializer,
    UserRecommendationSerializer
)


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class BlogPostViewSet(viewsets.ModelViewSet):
    """ViewSet for BlogPost CRUD and analytics"""
    queryset = BlogPost.objects.filter(status='published').prefetch_related('author', 'category', 'tags', 'comments')
    serializer_class = BlogPostSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'content', 'tags__name']
    ordering_fields = ['published_at', 'views_count', 'likes_count']
    ordering = ['-published_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return BlogPostListSerializer
        return BlogPostSerializer
    
    @action(detail=True, methods=['post'])
    def view(self, request, pk=None):
        """Record a view interaction"""
        post = self.get_object()
        post.views_count += 1
        post.save()
        
        # Log the interaction
        user = request.user if request.user.is_authenticated else None
        UserInteraction.objects.create(
            user=user,
            post=post,
            interaction_type='view',
            session_id=request.session.session_key,
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response({'status': 'view recorded'})
    
    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        """Like a blog post"""
        post = self.get_object()
        user = request.user
        
        # Check if user already liked
        interaction = UserInteraction.objects.filter(
            user=user, post=post, interaction_type='like'
        ).first()
        
        if interaction:
            return Response(
                {'status': 'already liked'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        post.likes_count += 1
        post.save()
        
        UserInteraction.objects.create(
            user=user,
            post=post,
            interaction_type='like',
            session_id=request.session.session_key
        )
        
        return Response({'status': 'post liked', 'likes_count': post.likes_count})
    
    @action(detail=True, methods=['get'])
    def engagement_stats(self, request, pk=None):
        """Get engagement statistics for a post"""
        post = self.get_object()
        interactions = UserInteraction.objects.filter(post=post)
        
        stats = {
            'views': post.views_count,
            'likes': post.likes_count,
            'comments': post.comments_count,
            'shares': interactions.filter(interaction_type='share').count(),
            'total_interactions': interactions.count(),
            'unique_users': interactions.values('user').distinct().count(),
        }
        
        if post.views_count > 0:
            stats['engagement_rate'] = (
                (stats['total_interactions'] / post.views_count) * 100
            )
        
        return Response(stats)
    
    @action(detail=False, methods=['get'])
    def trending(self, request):
        """Get trending posts based on recent engagement"""
        seven_days_ago = timezone.now() - timedelta(days=7)
        
        trending_posts = BlogPost.objects.filter(
            status='published',
            published_at__gte=seven_days_ago
        ).annotate(
            recent_engagement=Count('user_interactions'),
            engagement_rate=F('likes_count') + F('comments_count')
        ).order_by('-engagement_rate')[:10]
        
        serializer = self.get_serializer(trending_posts, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Get posts filtered by category"""
        category = request.query_params.get('category')
        if not category:
            return Response(
                {'error': 'category parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        posts = BlogPost.objects.filter(
            status='published',
            category__slug=category
        )
        
        page = self.paginate_queryset(posts)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(posts, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def top_authors(self, request):
        """Get top authors by engagement"""
        top_authors = User.objects.annotate(
            total_views=Sum('blog_posts__views_count'),
            total_engagement=Sum('blog_posts__likes_count') + Sum('blog_posts__comments_count'),
            posts_count=Count('blog_posts')
        ).filter(posts_count__gt=0).order_by('-total_engagement')[:10]
        
        data = [
            {
                'username': author.username,
                'total_views': author.total_views or 0,
                'total_engagement': author.total_engagement or 0,
                'posts_count': author.posts_count
            }
            for author in top_authors
        ]
        
        return Response(data)
    
    @staticmethod
    def get_client_ip(request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class CommentViewSet(viewsets.ModelViewSet):
    """ViewSet for Comment CRUD"""
    queryset = Comment.objects.filter(is_approved=True)
    serializer_class = CommentSerializer
    pagination_class = StandardResultsSetPagination
    
    def create(self, request, *args, **kwargs):
        """Create a new comment"""
        post_id = request.data.get('post')
        content = request.data.get('content')
        parent_id = request.data.get('parent', None)
        
        try:
            post = BlogPost.objects.get(id=post_id)
        except BlogPost.DoesNotExist:
            return Response(
                {'error': 'Post not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        comment = Comment.objects.create(
            post=post,
            author=request.user,
            content=content,
            parent_id=parent_id
        )
        
        post.comments_count += 1
        post.save()
        
        ActivityLog.objects.create(
            log_type='post_viewed',
            user=request.user,
            post=post,
            description=f"User {request.user.username} commented on {post.title}"
        )
        
        serializer = self.get_serializer(comment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def by_post(self, request):
        """Get comments for a specific post"""
        post_id = request.query_params.get('post')
        comments = Comment.objects.filter(post_id=post_id, is_approved=True, parent__isnull=True)
        
        page = self.paginate_queryset(comments)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(comments, many=True)
        return Response(serializer.data)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Category queries"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    
    @action(detail=True, methods=['get'])
    def posts(self, request, pk=None):
        """Get posts in a category"""
        category = self.get_object()
        posts = category.posts.filter(status='published')
        
        page = self.paginate_queryset(posts)
        if page is not None:
            serializer = BlogPostListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = BlogPostListSerializer(posts, many=True)
        return Response(serializer.data)


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Tag queries"""
    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class UserProfileViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for User profiles"""
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user's profile"""
        profile = UserProfile.objects.get(user=request.user)
        serializer = self.get_serializer(profile)
        return Response(serializer.data)


# Analytics ViewSets

class DailyAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for daily analytics"""
    queryset = DailyAnalytics.objects.all()
    serializer_class = DailyAnalyticsSerializer
    filter_backends = [filters.OrderingFilter]
    ordering = ['-date']
    
    @action(detail=False, methods=['get'])
    def current_week(self, request):
        """Get analytics for the current week"""
        now = timezone.now().date()
        week_ago = now - timedelta(days=7)
        
        analytics = DailyAnalytics.objects.filter(
            date__gte=week_ago,
            date__lte=now
        ).order_by('date')
        
        serializer = self.get_serializer(analytics, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get analytics summary"""
        now = timezone.now().date()
        month_ago = now - timedelta(days=30)
        
        analytics = DailyAnalytics.objects.filter(
            date__gte=month_ago,
            date__lte=now
        )
        
        summary = {
            'total_views': analytics.aggregate(Sum('total_views'))['total_views__sum'] or 0,
            'total_likes': analytics.aggregate(Sum('total_likes'))['total_likes__sum'] or 0,
            'total_comments': analytics.aggregate(Sum('total_comments'))['total_comments__sum'] or 0,
            'new_users': analytics.aggregate(Sum('new_users'))['new_users__sum'] or 0,
            'avg_daily_active_users': analytics.aggregate(Avg('active_users'))['active_users__avg'] or 0,
        }
        
        return Response(summary)


class CategoryAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for category analytics"""
    queryset = CategoryAnalytics.objects.all()
    serializer_class = CategoryAnalyticsSerializer
    filter_backends = [filters.OrderingFilter]
    ordering = ['-date']
    
    @action(detail=False, methods=['get'])
    def top_categories(self, request):
        """Get top categories by engagement"""
        days = int(request.query_params.get('days', 30))
        date_from = timezone.now().date() - timedelta(days=days)
        
        top_cats = CategoryAnalytics.objects.filter(
            date__gte=date_from
        ).values('category').annotate(
            total_views=Sum('views'),
            total_engagement=Sum('likes') + Sum('comments'),
            avg_engagement_rate=Avg('engagement_rate')
        ).order_by('-total_engagement')[:10]
        
        return Response(list(top_cats))


class PostAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for post analytics"""
    queryset = PostAnalytics.objects.all()
    serializer_class = PostAnalyticsSerializer
    
    @action(detail=False, methods=['get'])
    def top_posts(self, request):
        """Get top posts by views"""
        top_posts = PostAnalytics.objects.order_by('-total_views')[:10]
        serializer = self.get_serializer(top_posts, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def highest_engagement(self, request):
        """Get posts with highest engagement rate"""
        posts = PostAnalytics.objects.order_by('-engagement_rate')[:10]
        serializer = self.get_serializer(posts, many=True)
        return Response(serializer.data)


class UserEngagementMetricsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for user engagement metrics"""
    queryset = UserEngagementMetrics.objects.all()
    serializer_class = UserEngagementMetricsSerializer
    
    @action(detail=False, methods=['get'])
    def top_readers(self, request):
        """Get top readers by engagement score"""
        readers = UserEngagementMetrics.objects.order_by('-engagement_score')[:10]
        serializer = self.get_serializer(readers, many=True)
        return Response(serializer.data)


class ActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for activity logs"""
    queryset = ActivityLog.objects.all()
    serializer_class = ActivityLogSerializer
    pagination_class = StandardResultsSetPagination
    ordering = ['-timestamp']
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent activity"""
        hours = int(request.query_params.get('hours', 24))
        time_from = timezone.now() - timedelta(hours=hours)
        
        activities = ActivityLog.objects.filter(timestamp__gte=time_from)
        
        page = self.paginate_queryset(activities)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(activities, many=True)
        return Response(serializer.data)


class UserRecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for personalized post recommendations
    
    Uses an intelligent recommendation engine that combines:
    - Collaborative filtering (similar user behavior)
    - Content-based filtering (category/tag similarity)
    - Trending analysis (popular posts)
    - Author engagement (favorite authors)
    """
    serializer_class = UserRecommendationSerializer
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        """Get recommendations for the current user"""
        user_id = self.request.query_params.get('user_id')
        
        if not user_id:
            # Return recommendations for authenticated user
            if self.request.user.is_authenticated:
                return UserRecommendation.objects.filter(
                    user=self.request.user
                ).select_related('post', 'post__author', 'post__category').order_by(
                    '-relevance_score'
                )
            return UserRecommendation.objects.none()
        
        # Allow filtering by user_id if specified
        return UserRecommendation.objects.filter(
            user_id=user_id
        ).select_related('post', 'post__author', 'post__category').order_by(
            '-relevance_score'
        )
    
    @action(detail=False, methods=['get'])
    def my_recommendations(self, request):
        """Get personalized recommendations for current user"""
        if not request.user.is_authenticated:
            return Response(
                {'error': 'User must be authenticated'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        limit = int(request.query_params.get('limit', 5))
        recommendations = UserRecommendation.objects.filter(
            user=request.user
        ).select_related('post', 'post__author', 'post__category').order_by(
            '-relevance_score'
        )[:limit]
        
        serializer = self.get_serializer(recommendations, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def generate(self, request):
        """
        Generate or refresh recommendations for current user
        
        Uses the intelligent recommendation engine to calculate
        personalized post suggestions based on interaction history.
        """
        if not request.user.is_authenticated:
            return Response(
                {'error': 'User must be authenticated'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        limit = int(request.data.get('limit', 10))
        
        try:
            engine = RecommendationEngine(request.user)
            recommendations = engine.generate_recommendations(limit=limit)
            
            if not recommendations:
                return Response({
                    'message': 'No recommendations available',
                    'recommendations': []
                }, status=status.HTTP_200_OK)
            
            # Save recommendations to database
            created_count = 0
            for post, score, reason in recommendations:
                _, created = UserRecommendation.objects.update_or_create(
                    user=request.user,
                    post=post,
                    defaults={
                        'relevance_score': score,
                        'reason': reason,
                    }
                )
                if created:
                    created_count += 1
            
            # Return the saved recommendations
            saved_recommendations = UserRecommendation.objects.filter(
                user=request.user
            ).select_related('post', 'post__author', 'post__category').order_by(
                '-relevance_score'
            )[:limit]
            
            serializer = self.get_serializer(saved_recommendations, many=True)
            return Response({
                'message': f'Generated {created_count} new recommendations',
                'total_recommendations': len(recommendations),
                'recommendations': serializer.data
            })
        
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def mark_clicked(self, request, pk=None):
        """Mark a recommendation as clicked"""
        recommendation = self.get_object()
        recommendation.clicked = True
        recommendation.clicked_at = timezone.now()
        recommendation.save()
        
        serializer = self.get_serializer(recommendation)
        return Response(serializer.data)

