from celery import shared_task
from analytics.pipelines import AnalyticsPipeline


@shared_task
def run_daily_analytics():
    """Celery task to run daily analytics aggregation"""
    try:
        AnalyticsPipeline.aggregate_daily_analytics()
        AnalyticsPipeline.aggregate_post_analytics()
        return "Daily analytics completed"
    except Exception as e:
        return f"Error in daily analytics: {str(e)}"


@shared_task
def aggregate_category_data():
    """Celery task to aggregate category analytics"""
    try:
        AnalyticsPipeline.aggregate_category_analytics()
        return "Category analytics completed"
    except Exception as e:
        return f"Error in category analytics: {str(e)}"


@shared_task
def calculate_user_metrics():
    """Celery task to calculate user engagement metrics"""
    try:
        AnalyticsPipeline.calculate_user_engagement_metrics()
        return "User engagement metrics completed"
    except Exception as e:
        return f"Error in user metrics: {str(e)}"
