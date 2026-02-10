from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.utils import timezone
from blog.models import BlogPost, UserProfile, ActivityLog, UserInteraction, Comment
from analytics.models import PostAnalytics, UserEngagementMetrics


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create user profile when a new user is created"""
    if created:
        UserProfile.objects.get_or_create(user=instance)
        
        # Log user signup
        ActivityLog.objects.create(
            log_type='user_signup',
            user=instance,
            description=f'New user {instance.username} signed up'
        )


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save user profile when user is saved"""
    if hasattr(instance, 'profile'):
        instance.profile.save()


@receiver(pre_save, sender=BlogPost)
def create_post_analytics(sender, instance, **kwargs):
    """Create analytics record when post is published"""
    if instance.pk is None:  # New post
        return
    
    old_instance = BlogPost.objects.filter(pk=instance.pk).first()
    
    # Check if post is being published
    if old_instance and old_instance.status != 'published' and instance.status == 'published':
        instance.published_at = timezone.now()
        
        # Log post publication
        ActivityLog.objects.create(
            log_type='post_published',
            user=instance.author,
            post=instance,
            description=f'Post "{instance.title}" was published'
        )


@receiver(post_save, sender=BlogPost)
def ensure_post_analytics_exists(sender, instance, created, **kwargs):
    """Ensure analytics record exists for published posts"""
    if instance.status == 'published' and created:
        PostAnalytics.objects.get_or_create(
            post=instance,
            defaults={
                'total_views': instance.views_count,
                'unique_viewers': 0,
                'engagement_rate': 0,
                'bounce_rate': 0,
            }
        )


@receiver(post_save, sender=Comment)
def update_post_comment_count(sender, instance, created, **kwargs):
    """Update post comment count when a comment is created"""
    if created and instance.is_approved:
        post = instance.post
        post.comments_count = post.comments.filter(is_approved=True).count()
        post.save()
        
        # Log comment activity
        ActivityLog.objects.create(
            log_type='post_viewed',
            user=instance.author,
            post=post,
            description=f'User {instance.author.username} commented on {post.title}'
        )


@receiver(post_save, sender=UserInteraction)
def update_post_metrics_on_interaction(sender, instance, created, **kwargs):
    """Update post metrics when user interaction is recorded"""
    if created:
        post = instance.post
        
        # Update view count
        if instance.interaction_type == 'view':
            post.views_count += 1
        
        # Update analytics
        post_analytics, _ = PostAnalytics.objects.get_or_create(post=post)
        
        if instance.interaction_type == 'view':
            post_analytics.total_views += 1
        
        post.save()
        post_analytics.save()


@receiver(post_save, sender=UserEngagementMetrics)
def log_engagement_milestone(sender, instance, created, **kwargs):
    """Log engagement milestones"""
    if not created and instance.engagement_score > 100:
        # Log high engagement
        ActivityLog.objects.create(
            log_type='engagement_spike',
            user=instance.user,
            description=f'User {instance.user.username} reached high engagement score',
            metadata={'score': instance.engagement_score}
        )
