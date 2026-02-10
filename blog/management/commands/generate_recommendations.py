"""
Management command to generate personalized blog post recommendations for all users
"""

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from blog.recommendations import generate_all_recommendations, RecommendationEngine
from blog.models import UserRecommendation
from django.contrib.auth.models import User
import time


class Command(BaseCommand):
    help = 'Generate personalized blog post recommendations for all active users'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--limit',
            type=int,
            default=10,
            help='Number of recommendations per user (default: 10)'
        )
        parser.add_argument(
            '--user-id',
            type=int,
            help='Generate recommendations for specific user ID'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear old recommendations before generating new ones'
        )
    
    def handle(self, *args, **options):
        start_time = time.time()
        self.stdout.write(self.style.SUCCESS('Starting recommendation generation...'))
        
        limit = options['limit']
        clear_old = options['clear']
        user_id = options['user_id']
        
        try:
            if clear_old:
                count, _ = UserRecommendation.objects.all().delete()
                self.stdout.write(
                    self.style.WARNING(f'Cleared {count} old recommendations')
                )
            
            if user_id:
                # Generate for specific user
                try:
                    user = User.objects.get(id=user_id)
                    engine = RecommendationEngine(user)
                    recommendations = engine.generate_recommendations(limit=limit)
                    
                    if not recommendations:
                        self.stdout.write(
                            self.style.WARNING(f'No recommendations found for user {user.username}')
                        )
                        return
                    
                    # Save to database
                    count = 0
                    for post, score, reason in recommendations:
                        UserRecommendation.objects.update_or_create(
                            user=user,
                            post=post,
                            defaults={
                                'relevance_score': score,
                                'reason': reason,
                            }
                        )
                        count += 1
                    
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'\nGenerated {count} recommendations for {user.username}'
                        )
                    )
                    
                except User.DoesNotExist:
                    raise CommandError(f'User with ID {user_id} does not exist')
            else:
                # Generate for all users
                stats = generate_all_recommendations(limit_per_user=limit)
                
                self.stdout.write(self.style.SUCCESS(f'\n{"="*50}'))
                self.stdout.write(self.style.SUCCESS('Recommendation Generation Summary'))
                self.stdout.write(self.style.SUCCESS(f'{"="*50}'))
                self.stdout.write(
                    self.style.SUCCESS(f"Total users processed: {stats['total_users']}")
                )
                self.stdout.write(
                    self.style.SUCCESS(f"Total recommendations created: {stats['total_recommendations']}")
                )
                self.stdout.write(
                    self.style.WARNING(f"Users skipped (no interactions): {stats['skipped_users']}")
                )
            
            elapsed_time = time.time() - start_time
            self.stdout.write(
                self.style.SUCCESS(f'\n✓ Completed in {elapsed_time:.2f} seconds')
            )
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {str(e)}'))
            raise CommandError(f'Failed to generate recommendations: {str(e)}')
