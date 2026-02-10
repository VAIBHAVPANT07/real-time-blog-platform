from django.contrib import admin
from .models import (
    DailyAnalytics, CategoryAnalytics, PostAnalytics, UserEngagementMetrics
)


@admin.register(DailyAnalytics)
class DailyAnalyticsAdmin(admin.ModelAdmin):
    list_display = (
        'date', 'total_views', 'unique_viewers', 
        'total_likes', 'total_comments', 'active_users'
    )
    list_filter = ('date',)
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Date', {
            'fields': ('date',)
        }),
        ('Views & Viewers', {
            'fields': ('total_views', 'unique_viewers')
        }),
        ('Engagement', {
            'fields': ('total_likes', 'total_comments', 'total_shares')
        }),
        ('Users & Content', {
            'fields': ('new_users', 'active_users', 'posts_published')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CategoryAnalytics)
class CategoryAnalyticsAdmin(admin.ModelAdmin):
    list_display = (
        'category', 'date', 'views', 'likes', 
        'comments', 'engagement_rate'
    )
    list_filter = ('category', 'date')
    readonly_fields = ('created_at',)


@admin.register(PostAnalytics)
class PostAnalyticsAdmin(admin.ModelAdmin):
    list_display = (
        'post', 'total_views', 'unique_viewers', 
        'engagement_rate', 'last_updated'
    )
    list_filter = ('last_updated',)
    search_fields = ('post__title',)
    readonly_fields = ('last_updated',)


@admin.register(UserEngagementMetrics)
class UserEngagementMetricsAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'total_posts_read', 'total_likes_given',
        'total_comments_written', 'engagement_score'
    )
    search_fields = ('user__username',)
    readonly_fields = ('created_at', 'updated_at')

