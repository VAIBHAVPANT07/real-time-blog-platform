from django.core.management.base import BaseCommand
from analytics.pipelines import AnalyticsPipeline


class Command(BaseCommand):
    help = 'Run the analytics pipeline to aggregate data'
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Running analytics pipeline...'))
        
        try:
            AnalyticsPipeline.run_pipeline()
            self.stdout.write(
                self.style.SUCCESS('✓ Analytics pipeline completed successfully!')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'✗ Error running pipeline: {str(e)}')
            )
