"""
Analytics pipeline for aggregating blog data and generating insights
"""

from django.utils import timezone
from django.db.models import Count, Sum, Avg, Q
from datetime import timedelta
from blog.models import BlogPost, UserInteraction, Comment, UserProfile
from analytics.models import (
    DailyAnalytics, CategoryAnalytics, PostAnalytics, UserEngagementMetrics
)
from django.contrib.auth.models import User


class AnalyticsPipeline:
    """Main analytics pipeline for processing blog data"""
    
    @staticmethod
    def aggregate_daily_analytics():
        """Aggregate daily analytics data"""
        today = timezone.now().date()
        
        # Get interactions from today
        today_interactions = UserInteraction.objects.filter(
            timestamp__date=today
        )
        
        # Count different interactions
        views = today_interactions.filter(interaction_type='view').count()
        likes = today_interactions.filter(interaction_type='like').count()
        shares = today_interactions.filter(interaction_type='share').count()
        
        # Get comments
        comments = Comment.objects.filter(
            created_at__date=today
        ).count()
        
        # Get unique viewers
        unique_viewers = today_interactions.values('user').distinct().count()
        
        # Get new users
        new_users = User.objects.filter(
            date_joined__date=today
        ).count()
        
        # Get active users
        active_users = today_interactions.values('user').distinct().count()
        
        # Get published posts
        posts_published = BlogPost.objects.filter(
            published_at__date=today
        ).count()
        
        # Create or update daily analytics
        daily_analytics, created = DailyAnalytics.objects.get_or_create(
            date=today,
            defaults={
                'total_views': views,
                'unique_viewers': unique_viewers,
                'total_likes': likes,
                'total_comments': comments,
                'total_shares': shares,
                'new_users': new_users,
                'active_users': active_users,
                'posts_published': posts_published,
            }
        )
        
        if not created:
            daily_analytics.total_views = views
            daily_analytics.unique_viewers = unique_viewers
            daily_analytics.total_likes = likes
            daily_analytics.total_comments = comments
            daily_analytics.total_shares = shares
            daily_analytics.new_users = new_users
            daily_analytics.active_users = active_users
            daily_analytics.posts_published = posts_published
            daily_analytics.save()
        
        return daily_analytics
    
    @staticmethod
    def aggregate_category_analytics():
        """Aggregate category-wise analytics"""
        today = timezone.now().date()
        
        # Get all published posts with their categories
        posts = BlogPost.objects.filter(
            status='published',
            category__isnull=False
        ).values('category__name').annotate(
            total_views=Sum('views_count'),
            total_likes=Sum('likes_count'),
            total_comments=Sum('comments_count'),
        )
        
        for post_data in posts:
            category_name = post_data['category__name']
            views = post_data['total_views'] or 0
            likes = post_data['total_likes'] or 0
            comments = post_data['total_comments'] or 0
            shares = 0
            
            total_interactions = likes + comments
            engagement_rate = (total_interactions / views * 100) if views > 0 else 0
            
            CategoryAnalytics.objects.update_or_create(
                category=category_name,
                date=today,
                defaults={
                    'views': views,
                    'likes': likes,
                    'comments': comments,
                    'shares': shares,
                    'engagement_rate': engagement_rate,
                }
            )
    
    @staticmethod
    def aggregate_post_analytics():
        """Update analytics for individual posts"""
        posts = BlogPost.objects.filter(status='published')
        
        for post in posts:
            interactions = UserInteraction.objects.filter(post=post)
            
            unique_viewers = interactions.filter(
                interaction_type='view'
            ).values('user').distinct().count()
            
            total_interactions = interactions.count()
            engagement_rate = (
                (total_interactions / post.views_count * 100) 
                if post.views_count > 0 else 0
            )
            
            # Simulate traffic sources (in real app, would track in UserInteraction)
            traffic_sources = {
                'direct': int(post.views_count * 0.4),
                'organic': int(post.views_count * 0.3),
                'social': int(post.views_count * 0.2),
                'referral': int(post.views_count * 0.1),
            }
            
            # Simulate device analytics
            device_analytics = {
                'desktop': int(post.views_count * 0.6),
                'mobile': int(post.views_count * 0.35),
                'tablet': int(post.views_count * 0.05),
            }
            
            PostAnalytics.objects.update_or_create(
                post=post,
                defaults={
                    'total_views': post.views_count,
                    'unique_viewers': unique_viewers,
                    'avg_time_on_page': 120,  # Default 2 minutes
                    'bounce_rate': 25.5,
                    'engagement_rate': engagement_rate,
                    'traffic_sources': traffic_sources,
                    'device_analytics': device_analytics,
                }
            )
    
    @staticmethod
    def calculate_user_engagement_metrics():
        """Calculate engagement metrics for users"""
        users = User.objects.filter(is_active=True)
        
        for user in users:
            total_posts_read = UserInteraction.objects.filter(
                user=user,
                interaction_type='view'
            ).count()
            
            total_likes_given = UserInteraction.objects.filter(
                user=user,
                interaction_type='like'
            ).count()
            
            total_comments_written = Comment.objects.filter(
                author=user
            ).count()
            
            total_shares = UserInteraction.objects.filter(
                user=user,
                interaction_type='share'
            ).count()
            
            # Get favorite categories
            favorite_categories = {}
            user_posts = UserInteraction.objects.filter(
                user=user,
                interaction_type='view'
            ).values('post__category__name').annotate(
                count=Count('id')
            )
            
            for item in user_posts:
                if item['post__category__name']:
                    favorite_categories[item['post__category__name']] = item['count']
            
            # Calculate engagement score
            engagement_score = (
                (total_posts_read * 1) +
                (total_likes_given * 2) +
                (total_comments_written * 3) +
                (total_shares * 2.5)
            )
            
            last_activity = UserInteraction.objects.filter(
                user=user
            ).order_by('-timestamp').first()
            
            last_activity_at = last_activity.timestamp if last_activity else None
            
            UserEngagementMetrics.objects.update_or_create(
                user=user,
                defaults={
                    'total_posts_read': total_posts_read,
                    'avg_reading_time': 120,
                    'total_likes_given': total_likes_given,
                    'total_comments_written': total_comments_written,
                    'total_shares': total_shares,
                    'favorite_categories': favorite_categories,
                    'last_activity_at': last_activity_at,
                    'engagement_score': engagement_score,
                }
            )
    
    @staticmethod
    def run_pipeline():
        """Run the complete analytics pipeline"""
        print("Starting analytics pipeline...")
        
        AnalyticsPipeline.aggregate_daily_analytics()
        print("✓ Daily analytics aggregated")
        
        AnalyticsPipeline.aggregate_category_analytics()
        print("✓ Category analytics aggregated")
        
        AnalyticsPipeline.aggregate_post_analytics()
        print("✓ Post analytics aggregated")
        
        AnalyticsPipeline.calculate_user_engagement_metrics()
        print("✓ User engagement metrics calculated")
        
        print("Analytics pipeline completed!")


class DataExporter:
    """Export analytics data for reports and dashboards"""
    
    @staticmethod
    def export_daily_analytics(days=30):
        """Export daily analytics for the last N days"""
        date_from = timezone.now().date() - timedelta(days=days)
        
        analytics = DailyAnalytics.objects.filter(
            date__gte=date_from
        ).order_by('date').values()
        
        return list(analytics)
    
    @staticmethod
    def export_category_analytics(days=30):
        """Export category analytics for the last N days"""
        date_from = timezone.now().date() - timedelta(days=days)
        
        analytics = CategoryAnalytics.objects.filter(
            date__gte=date_from
        ).order_by('date').values()
        
        return list(analytics)
    
    @staticmethod
    def export_top_posts(limit=10):
        """Export top posts by engagement"""
        posts = PostAnalytics.objects.order_by(
            '-engagement_rate'
        )[:limit].values()
        
        return list(posts)
    
    @staticmethod
    def export_user_engagement(limit=10):
        """Export top users by engagement"""
        users = UserEngagementMetrics.objects.order_by(
            '-engagement_score'
        )[:limit].values()
        
        return list(users)
