import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blog_platform.settings')

app = Celery('blog_platform')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Periodic tasks
app.conf.beat_schedule = {
    'run-analytics-daily': {
        'task': 'analytics.tasks.run_daily_analytics',
        'schedule': crontab(hour=0, minute=0),  # Run daily at midnight
    },
    'aggregate-category-analytics': {
        'task': 'analytics.tasks.aggregate_category_data',
        'schedule': crontab(hour=6, minute=0),  # Run daily at 6 AM
    },
    'calculate-user-metrics': {
        'task': 'analytics.tasks.calculate_user_metrics',
        'schedule': crontab(hour=12, minute=0),  # Run daily at noon
    },
}

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
