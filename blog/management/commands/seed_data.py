from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from blog.models import (
    BlogPost, Comment, UserInteraction, ActivityLog,
    Category, Tag, UserProfile
)
import random
from datetime import timedelta
from faker import Faker

fake = Faker()


class Command(BaseCommand):
    help = 'Seed the database with sample blog data'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--users',
            type=int,
            default=10,
            help='Number of users to create'
        )
        parser.add_argument(
            '--posts',
            type=int,
            default=50,
            help='Number of blog posts to create'
        )
        parser.add_argument(
            '--comments',
            type=int,
            default=200,
            help='Number of comments to create'
        )
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting data seeding...'))
        
        num_users = options['users']
        num_posts = options['posts']
        num_comments = options['comments']
        
        # Create categories
        self.stdout.write('Creating categories...')
        categories = self._create_categories()
        
        # Create tags
        self.stdout.write('Creating tags...')
        tags = self._create_tags()
        
        # Create users
        self.stdout.write(f'Creating {num_users} users...')
        users = self._create_users(num_users)
        
        # Create blog posts
        self.stdout.write(f'Creating {num_posts} blog posts...')
        posts = self._create_blog_posts(num_posts, users, categories, tags)
        
        # Create comments
        self.stdout.write(f'Creating {num_comments} comments...')
        self._create_comments(num_comments, users, posts)
        
        # Create user interactions
        self.stdout.write('Creating user interactions...')
        self._create_user_interactions(users, posts)
        
        self.stdout.write(
            self.style.SUCCESS('✓ Data seeding completed successfully!')
        )
    
    def _create_categories(self):
        categories_data = [
            ('Technology', 'technology'),
            ('Business', 'business'),
            ('Lifestyle', 'lifestyle'),
            ('Health', 'health'),
            ('Travel', 'travel'),
            ('Food', 'food'),
            ('Entertainment', 'entertainment'),
            ('Science', 'science'),
        ]
        
        categories = []
        for name, slug in categories_data:
            cat, created = Category.objects.get_or_create(
                name=name,
                defaults={'slug': slug, 'description': f'{name} related articles'}
            )
            categories.append(cat)
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {len(categories)} categories'))
        return categories
    
    def _create_tags(self):
        tags_data = [
            'python', 'django', 'web-development', 'machine-learning',
            'blockchain', 'startup', 'productivity', 'wellness',
            'sustainability', 'innovation', 'career', 'education'
        ]
        
        tags = []
        for tag_name in tags_data:
            tag, created = Tag.objects.get_or_create(
                name=tag_name,
                defaults={'slug': tag_name}
            )
            tags.append(tag)
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {len(tags)} tags'))
        return tags
    
    def _create_users(self, num_users):
        users = []
        for i in range(num_users):
            username = f'user_{i+1}'
            email = f'user{i+1}@example.com'
            
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': fake.first_name(),
                    'last_name': fake.last_name(),
                }
            )
            
            if created:
                user.set_password('testpass123')
                user.save()
                
                UserProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'bio': fake.text(max_nb_chars=200),
                        'total_posts': 0,
                        'total_followers': random.randint(5, 500),
                    }
                )
            
            users.append(user)
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {len(users)} users'))
        return users
    
    def _create_blog_posts(self, num_posts, users, categories, tags):
        posts = []
        
        for i in range(num_posts):
            author = random.choice(users)
            category = random.choice(categories)
            post_tags = random.sample(tags, k=random.randint(1, 4))
            
            publish_date = timezone.now() - timedelta(days=random.randint(1, 90))
            
            post, created = BlogPost.objects.get_or_create(
                slug=f'post-{i+1}-{fake.slug()}',
                defaults={
                    'title': fake.sentence(nb_words=8),
                    'author': author,
                    'category': category,
                    'content': fake.text(max_nb_chars=2000),
                    'excerpt': fake.text(max_nb_chars=300),
                    'status': 'published',
                    'published_at': publish_date,
                    'views_count': random.randint(10, 5000),
                    'likes_count': random.randint(0, 500),
                    'comments_count': random.randint(0, 50),
                }
            )
            
            if created:
                post.tags.set(post_tags)
            
            posts.append(post)
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {len(posts)} blog posts'))
        return posts
    
    def _create_comments(self, num_comments, users, posts):
        for i in range(num_comments):
            author = random.choice(users)
            post = random.choice(posts)
            
            Comment.objects.get_or_create(
                id=f'{post.id}-comment-{i}',
                defaults={
                    'post': post,
                    'author': author,
                    'content': fake.sentence(nb_words=20),
                    'is_approved': True,
                }
            )
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created {num_comments} comments'))
    
    def _create_user_interactions(self, users, posts):
        interactions_created = 0
        
        for post in posts:
            # Create views
            num_views = random.randint(10, 200)
            for _ in range(num_views):
                user = random.choice(users)
                UserInteraction.objects.get_or_create(
                    user=user,
                    post=post,
                    interaction_type='view',
                    timestamp=timezone.now() - timedelta(hours=random.randint(1, 72)),
                )
            
            # Create likes
            num_likes = random.randint(5, 50)
            for _ in range(num_likes):
                user = random.choice(users)
                UserInteraction.objects.get_or_create(
                    user=user,
                    post=post,
                    interaction_type='like',
                )
            
            interactions_created += num_views + num_likes
        
        self.stdout.write(
            self.style.SUCCESS(f'  ✓ Created {interactions_created} interactions')
        )
