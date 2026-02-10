from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    BlogPostViewSet, CommentViewSet, CategoryViewSet, TagViewSet,
    UserProfileViewSet, DailyAnalyticsViewSet, CategoryAnalyticsViewSet,
    PostAnalyticsViewSet, UserEngagementMetricsViewSet, ActivityLogViewSet,
    UserRecommendationViewSet
)

router = DefaultRouter()
router.register(r'blog-posts', BlogPostViewSet, basename='blogpost')
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'tags', TagViewSet, basename='tag')
router.register(r'profiles', UserProfileViewSet, basename='profile')
router.register(r'analytics/daily', DailyAnalyticsViewSet, basename='daily-analytics')
router.register(r'analytics/categories', CategoryAnalyticsViewSet, basename='category-analytics')
router.register(r'analytics/posts', PostAnalyticsViewSet, basename='post-analytics')
router.register(r'analytics/users', UserEngagementMetricsViewSet, basename='user-engagement')
router.register(r'activity-logs', ActivityLogViewSet, basename='activity-log')
router.register(r'recommendations', UserRecommendationViewSet, basename='recommendation')

urlpatterns = [
    path('', include(router.urls)),
]
