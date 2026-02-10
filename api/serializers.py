from rest_framework import serializers
from django.contrib.auth.models import User
from blog.models import (
    BlogPost, Comment, UserInteraction, ActivityLog, 
    Category, Tag, UserProfile, UserRecommendation
)
from analytics.models import (
    DailyAnalytics, CategoryAnalytics, PostAnalytics, 
    UserEngagementMetrics
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserProfile
        fields = ['user', 'bio', 'profile_picture', 'social_links', 
                 'total_posts', 'total_followers', 'created_at']


class CategorySerializer(serializers.ModelSerializer):
    post_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'post_count', 'created_at']
    
    def get_post_count(self, obj):
        return obj.posts.filter(status='published').count()


class TagSerializer(serializers.ModelSerializer):
    post_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug', 'post_count']
    
    def get_post_count(self, obj):
        return obj.posts.filter(status='published').count()


class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    replies = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = ['id', 'author', 'content', 'is_approved', 'created_at', 
                 'updated_at', 'replies']
    
    def get_replies(self, obj):
        replies = obj.replies.filter(is_approved=True)
        return CommentSerializer(replies, many=True).data


class BlogPostSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(read_only=True, many=True)
    comments = CommentSerializer(read_only=True, many=True)
    engagement_rate = serializers.SerializerMethodField()
    
    class Meta:
        model = BlogPost
        fields = [
            'id', 'title', 'slug', 'author', 'category', 'tags',
            'content', 'excerpt', 'featured_image', 'status',
            'views_count', 'likes_count', 'comments_count',
            'engagement_rate', 'comments', 'created_at', 
            'updated_at', 'published_at'
        ]
    
    def get_engagement_rate(self, obj):
        if obj.views_count == 0:
            return 0
        interactions = obj.likes_count + obj.comments_count
        return round((interactions / obj.views_count) * 100, 2)


class BlogPostListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views"""
    author = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    engagement_rate = serializers.SerializerMethodField()
    
    class Meta:
        model = BlogPost
        fields = [
            'id', 'title', 'slug', 'author', 'category',
            'excerpt', 'featured_image', 'views_count',
            'likes_count', 'comments_count', 'engagement_rate',
            'published_at'
        ]
    
    def get_engagement_rate(self, obj):
        if obj.views_count == 0:
            return 0
        interactions = obj.likes_count + obj.comments_count
        return round((interactions / obj.views_count) * 100, 2)


class UserInteractionSerializer(serializers.ModelSerializer):
    post_title = serializers.CharField(source='post.title', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = UserInteraction
        fields = [
            'id', 'user_username', 'post_title', 'interaction_type',
            'timestamp', 'session_id'
        ]


class ActivityLogSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True, allow_null=True)
    post_title = serializers.CharField(source='post.title', read_only=True, allow_null=True)
    
    class Meta:
        model = ActivityLog
        fields = [
            'id', 'log_type', 'user_username', 'post_title',
            'description', 'metadata', 'timestamp'
        ]


class DailyAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyAnalytics
        fields = [
            'id', 'date', 'total_views', 'unique_viewers',
            'total_likes', 'total_comments', 'total_shares',
            'new_users', 'active_users', 'posts_published',
            'created_at', 'updated_at'
        ]


class CategoryAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoryAnalytics
        fields = [
            'id', 'category', 'date', 'views', 'likes',
            'comments', 'shares', 'engagement_rate', 'created_at'
        ]


class PostAnalyticsSerializer(serializers.ModelSerializer):
    post_title = serializers.CharField(source='post.title', read_only=True)
    
    class Meta:
        model = PostAnalytics
        fields = [
            'id', 'post_title', 'total_views', 'unique_viewers',
            'avg_time_on_page', 'bounce_rate', 'engagement_rate',
            'traffic_sources', 'geographic_data', 'device_analytics',
            'last_updated'
        ]


class UserEngagementMetricsSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = UserEngagementMetrics
        fields = [
            'id', 'username', 'total_posts_read', 'avg_reading_time',
            'total_likes_given', 'total_comments_written', 'total_shares',
            'favorite_categories', 'last_activity_at', 'engagement_score',
            'created_at', 'updated_at'
        ]


class UserRecommendationSerializer(serializers.ModelSerializer):
    """Serializer for personalized post recommendations"""
    post = BlogPostListSerializer(read_only=True)
    reason_display = serializers.CharField(source='get_reason_display', read_only=True)
    
    class Meta:
        model = UserRecommendation
        fields = [
            'id', 'post', 'relevance_score', 'reason', 'reason_display',
            'clicked', 'clicked_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'clicked', 'clicked_at', 'created_at', 'updated_at']
