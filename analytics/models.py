from django.db import models
from django.contrib.auth.models import User
from blog.models import BlogPost, UserInteraction
import uuid


class DailyAnalytics(models.Model):
    """Daily analytics aggregation"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField(unique=True, db_index=True)
    
    # Views
    total_views = models.IntegerField(default=0)
    unique_viewers = models.IntegerField(default=0)
    
    # Engagement
    total_likes = models.IntegerField(default=0)
    total_comments = models.IntegerField(default=0)
    total_shares = models.IntegerField(default=0)
    
    # Users
    new_users = models.IntegerField(default=0)
    active_users = models.IntegerField(default=0)
    
    # Content
    posts_published = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date']
    
    def __str__(self):
        return f"Analytics for {self.date}"


class CategoryAnalytics(models.Model):
    """Category-wise analytics"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.CharField(max_length=100)
    date = models.DateField()
    
    # Metrics
    views = models.IntegerField(default=0)
    likes = models.IntegerField(default=0)
    comments = models.IntegerField(default=0)
    shares = models.IntegerField(default=0)
    
    # Engagement rate
    engagement_rate = models.FloatField(default=0.0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('category', 'date')
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.category} - {self.date}"


class PostAnalytics(models.Model):
    """Post-specific analytics"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.OneToOneField(BlogPost, on_delete=models.CASCADE, related_name='analytics')
    
    # Views and engagement
    total_views = models.IntegerField(default=0)
    unique_viewers = models.IntegerField(default=0)
    avg_time_on_page = models.IntegerField(default=0)  # in seconds
    
    bounce_rate = models.FloatField(default=0.0)
    engagement_rate = models.FloatField(default=0.0)
    
    # Traffic sources
    traffic_sources = models.JSONField(default=dict)  # {direct, organic, social, referral}
    
    # Geographic data
    geographic_data = models.JSONField(default=dict)  # {country: count}
    device_analytics = models.JSONField(default=dict)  # {mobile, desktop, tablet}
    
    last_updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Analytics for {self.post.title}"


class UserEngagementMetrics(models.Model):
    """User engagement tracking"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='engagement_metrics')
    
    # Read behavior
    total_posts_read = models.IntegerField(default=0)
    avg_reading_time = models.IntegerField(default=0)  # in seconds
    
    # Engagement
    total_likes_given = models.IntegerField(default=0)
    total_comments_written = models.IntegerField(default=0)
    total_shares = models.IntegerField(default=0)
    
    # Categories interest
    favorite_categories = models.JSONField(default=dict)
    
    # Last activity
    last_activity_at = models.DateTimeField(null=True, blank=True)
    
    engagement_score = models.FloatField(default=0.0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Engagement Metrics for {self.user.username}"
