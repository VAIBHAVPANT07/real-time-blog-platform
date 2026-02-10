from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models import Q
import uuid


class Category(models.Model):
    """Category model for blog posts"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Tag(models.Model):
    """Tag model for blog posts"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(unique=True)
    
    def __str__(self):
        return self.name


class BlogPost(models.Model):
    """Main BlogPost model"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blog_posts')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='posts')
    tags = models.ManyToManyField(Tag, related_name='posts', blank=True)
    
    content = models.TextField()
    excerpt = models.CharField(max_length=500, blank=True)
    featured_image = models.ImageField(upload_to='blog_images/%Y/%m/', blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Engagement metrics
    views_count = models.IntegerField(default=0)
    likes_count = models.IntegerField(default=0)
    comments_count = models.IntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-published_at', '-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['author']),
            models.Index(fields=['status']),
            models.Index(fields=['published_at']),
        ]
    
    def __str__(self):
        return self.title
    
    def publish(self):
        """Publish the blog post"""
        self.status = 'published'
        self.published_at = timezone.now()
        self.save()


class Comment(models.Model):
    """Comment model for blog posts"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    
    content = models.TextField()
    is_approved = models.BooleanField(default=True)
    
    # Parent comment for nested replies
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['post']),
            models.Index(fields=['author']),
        ]
    
    def __str__(self):
        return f"Comment by {self.author} on {self.post}"


class UserInteraction(models.Model):
    """Track user interactions with blog posts"""
    INTERACTION_TYPES = [
        ('view', 'View'),
        ('like', 'Like'),
        ('unlike', 'Unlike'),
        ('comment', 'Comment'),
        ('share', 'Share'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='interactions')
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='user_interactions')
    
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPES)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    session_id = models.CharField(max_length=100, blank=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['post', 'timestamp']),
            models.Index(fields=['interaction_type', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.user} - {self.interaction_type} on {self.post}"


class ActivityLog(models.Model):
    """Real-time activity log for analytics"""
    LOG_TYPES = [
        ('user_signup', 'User Signup'),
        ('post_published', 'Post Published'),
        ('post_viewed', 'Post Viewed'),
        ('engagement_spike', 'Engagement Spike'),
        ('trending_content', 'Trending Content'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    log_type = models.CharField(max_length=50, choices=LOG_TYPES)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    post = models.ForeignKey(BlogPost, on_delete=models.SET_NULL, null=True, blank=True)
    
    description = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['log_type', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.log_type} - {self.timestamp}"


class UserProfile(models.Model):
    """Extended user profile"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True)
    social_links = models.JSONField(default=dict, blank=True)
    
    total_posts = models.IntegerField(default=0)
    total_followers = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} Profile"


class UserRecommendation(models.Model):
    """Personalized post recommendations for users based on interaction patterns"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recommendations')
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='recommended_to_users')
    
    # Recommendation score and metadata
    relevance_score = models.FloatField(default=0.0)  # 0-100 score
    reason = models.CharField(
        max_length=50,
        choices=[
            ('similar_category', 'Similar Category'),
            ('author_engagement', 'Author You Engage With'),
            ('trending', 'Trending Content'),
            ('tag_match', 'Tag Match'),
            ('collaborative', 'Users Like You Enjoyed This'),
        ],
        default='collaborative'
    )
    
    # Tracking
    clicked = models.BooleanField(default=False)
    clicked_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('user', 'post')
        ordering = ['-relevance_score']
        indexes = [
            models.Index(fields=['user', '-relevance_score']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Recommendation: {self.post.title} for {self.user.username} ({self.relevance_score})"
