"""
Recommendation Engine for Personalized Blog Post Suggestions

This module implements a hybrid recommendation system that combines:
1. Collaborative Filtering - Users who engaged with similar content
2. Content-Based Filtering - Category and tag similarity
3. Trending Analysis - Popular and trending posts
4. Author Engagement - Authors the user frequently reads
"""

from django.db.models import Q, Count, F, Avg
from django.utils import timezone
from datetime import timedelta
from .models import UserInteraction, UserRecommendation, BlogPost, User
from analytics.models import PostAnalytics


class RecommendationEngine:
    """Intelligent recommendation engine for blog posts"""
    
    def __init__(self, user):
        self.user = user
        self.user_interactions = UserInteraction.objects.filter(user=user)
        
    def get_user_preferences(self):
        """Extract user preferences from their interaction history"""
        interactions = self.user_interactions.values('post__category').annotate(
            count=Count('id')
        ).order_by('-count')
        
        engaged_tags = self.user_interactions.filter(
            post__tags__isnull=False
        ).values('post__tags__name').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        
        favorite_authors = self.user_interactions.values('post__author').annotate(
            count=Count('id')
        ).order_by('-count')[:3]
        
        return {
            'favorite_categories': [i['post__category'] for i in interactions[:3]],
            'favorite_tags': [t['post__tags__name'] for t in engaged_tags],
            'favorite_authors': [a['post__author'] for a in favorite_authors],
        }
    
    def calculate_collaborative_score(self, post):
        """
        Collaborative filtering: Find users with similar engagement patterns
        and recommend posts they liked that this user hasn't seen
        """
        # Get all interactions of the current user
        user_post_ids = self.user_interactions.values_list('post_id', flat=True)
        
        # Find posts that similar users engaged with
        similar_users = UserInteraction.objects.filter(
            post_id__in=user_post_ids
        ).exclude(user=self.user).values('user').annotate(
            similarity=Count('id')
        ).order_by('-similarity')[:10].values_list('user_id', flat=True)
        
        # Get engagement count from similar users
        similar_user_engagement = UserInteraction.objects.filter(
            user_id__in=similar_users,
            post=post
        ).count()
        
        # Normalize to 0-30 range
        return min((similar_user_engagement / max(len(similar_users), 1)) * 30, 30)
    
    def calculate_category_score(self, post):
        """Content-based: Recommend posts from categories user engages with"""
        preferences = self.get_user_preferences()
        
        score = 0
        if post.category_id in preferences['favorite_categories']:
            score += 20
        
        return score
    
    def calculate_tag_score(self, post):
        """Content-based: Recommend posts with tags user engages with"""
        preferences = self.get_user_preferences()
        post_tags = set(post.tags.values_list('name', flat=True))
        favorite_tags = set(preferences['favorite_tags'])
        
        # Calculate tag overlap
        tag_overlap = len(post_tags & favorite_tags)
        score = tag_overlap * 10  # 10 points per matching tag
        
        return score
    
    def calculate_author_score(self, post):
        """Recommend posts from authors user frequently reads"""
        preferences = self.get_user_preferences()
        
        score = 0
        if post.author_id in preferences['favorite_authors']:
            score += 25
        
        return score
    
    def calculate_trending_score(self, post):
        """Trending/popularity-based: Recommend viral content"""
        try:
            post_analytics = PostAnalytics.objects.get(post=post)
            
            # Recency boost - weight recent posts higher
            days_old = (timezone.now() - post.published_at).days
            recency_multiplier = max(1 - (days_old / 60), 0.5)  # Decay over 60 days
            
            # Calculate trending score (0-20)
            trending_score = (
                (post_analytics.total_views / 100) * 0.5 +  # View popularity
                (post.likes_count / 10) * 0.3 +              # Like engagement from BlogPost model
                (post_analytics.engagement_rate / 100) * 0.2  # Overall engagement
            ) * recency_multiplier
            
            return min(trending_score, 20)
        except PostAnalytics.DoesNotExist:
            return 0
    
    def calculate_relevance_score(self, post):
        """
        Calculate overall relevance score combining all factors
        
        Returns:
            tuple: (score, reason)
        """
        # Skip posts user already interacted with
        if self.user_interactions.filter(post=post).exists():
            return 0, None
        
        # Calculate individual component scores
        collaborative = self.calculate_collaborative_score(post)
        category = self.calculate_category_score(post)
        tags = self.calculate_tag_score(post)
        author = self.calculate_author_score(post)
        trending = self.calculate_trending_score(post)
        
        # Weighted combination (total 100 possible)
        total_score = (
            collaborative * 0.40 +  # Most important
            author * 0.20 +
            category * 0.15 +
            tags * 0.15 +
            trending * 0.10
        )
        
        # Determine recommendation reason based on highest contributor
        scores = {
            'collaborative': collaborative,
            'author_engagement': author,
            'category': category,
            'tag_match': tags,
            'trending': trending,
        }
        
        reason_map = {
            'collaborative': 'collaborative',
            'author_engagement': 'author_engagement',
            'category': 'similar_category',
            'tag_match': 'tag_match',
            'trending': 'trending',
        }
        
        reason = reason_map[max(scores, key=scores.get)]
        
        return min(total_score, 100), reason
    
    def generate_recommendations(self, limit=10):
        """
        Generate personalized recommendations for the user
        
        Args:
            limit: Number of recommendations to generate
            
        Returns:
            list: List of (post, score, reason) tuples
        """
        # Get all published posts
        all_posts = BlogPost.objects.filter(
            status='published',
            published_at__isnull=False
        ).exclude(
            user_interactions__user=self.user
        ).distinct()
        
        recommendations = []
        
        for post in all_posts[:limit * 3]:  # Check more posts, filter by score
            score, reason = self.calculate_relevance_score(post)
            
            # Only include posts with meaningful scores
            if score > 10:  # Minimum threshold
                recommendations.append((post, score, reason))
        
        # Sort by score and return top N
        recommendations.sort(key=lambda x: x[1], reverse=True)
        return recommendations[:limit]


def generate_all_recommendations(limit_per_user=10):
    """
    Generate recommendations for all active users
    
    Args:
        limit_per_user: Number of recommendations per user
    """
    # Get all users with at least some interaction history
    active_users = User.objects.filter(
        interactions__isnull=False
    ).distinct()
    
    stats = {
        'total_users': 0,
        'total_recommendations': 0,
        'skipped_users': 0,
    }
    
    for user in active_users:
        try:
            engine = RecommendationEngine(user)
            recommendations = engine.generate_recommendations(limit=limit_per_user)
            
            if not recommendations:
                stats['skipped_users'] += 1
                continue
            
            # Save recommendations to database
            for post, score, reason in recommendations:
                UserRecommendation.objects.update_or_create(
                    user=user,
                    post=post,
                    defaults={
                        'relevance_score': score,
                        'reason': reason,
                    }
                )
                stats['total_recommendations'] += 1
            
            stats['total_users'] += 1
        except Exception as e:
            print(f"Error generating recommendations for {user.username}: {str(e)}")
            stats['skipped_users'] += 1
    
    return stats


def get_user_recommendations(user, limit=5):
    """
    Get top recommendations for a specific user
    
    Args:
        user: User object
        limit: Number of recommendations to return
        
    Returns:
        QuerySet: Top recommendations ordered by relevance score
    """
    return UserRecommendation.objects.filter(
        user=user
    ).select_related('post', 'post__author', 'post__category').order_by(
        '-relevance_score'
    )[:limit]
