# Real-Time Blog Platform 🚀

A modern, scalable blog platform built with **Python, Django, PostgreSQL, and REST API**. Features real-time analytics, user engagement tracking, and comprehensive dashboards for content insights.

![Django](https://img.shields.io/badge/Django-5.0-green?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square)
![DRF](https://img.shields.io/badge/DRF-3.14-red?style=flat-square)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-13+-336791?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

## 📋 Features

### Core Blogging
- ✨ Create, update, and publish blog posts with rich content
- 📸 Featured images and multimedia support
- 🏷️ Tag and category management
- 💬 Threaded comments system with approval workflow
- 👤 User profiles with social links

### Real-Time Analytics
- 📊 Real-time engagement tracking (views, likes, comments, shares)
- 📈 Daily, weekly, and monthly analytics dashboards
- 🎯 Category-wise performance metrics
- 👥 User engagement scoring and behavior analysis
- 🔍 Traffic source attribution and device analytics

### Data Pipeline
- ⚙️ Automated analytics aggregation pipeline
- 📦 Clean and optimized data export
- 🔄 Real-time interaction logging
- 📉 Trend analysis and insights generation

### REST API
- 🔌 Comprehensive REST API with filtering and pagination
- 🔐 Authentication and permission management
- 📄 API documentation with browsable endpoints
- 🚀 High-performance query optimization

## 🏗️ Project Structure

```
blog_platform/
├── blog/                          # Core blog application
│   ├── models.py                  # Blog, Comment, UserInteraction models
│   ├── admin.py                   # Django admin configuration
│   ├── management/
│   │   └── commands/
│   │       └── seed_data.py       # Data seeding command
│   └── ...
├── analytics/                     # Analytics application
│   ├── models.py                  # DailyAnalytics, PostAnalytics models
│   ├── pipelines.py               # Analytics pipeline logic
│   ├── management/
│   │   └── commands/
│   │       └── run_analytics.py   # Pipeline execution command
│   └── ...
├── api/                           # REST API application
│   ├── serializers.py             # DRF serializers
│   ├── views.py                   # API viewsets
│   ├── urls.py                    # API routing
│   └── ...
├── blog_platform/
│   ├── settings.py                # Django configuration
│   ├── urls.py                    # Main URL routing
│   └── wsgi.py
├── static/
│   └── css/
│       └── style.css              # Styling
├── templates/                     # HTML templates (extensible)
├── manage.py
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment variables template
└── README.md
```

## 🗄️ Database Schema

### Core Models

```
BlogPost
├── title, slug, content
├── author (FK: User)
├── category (FK: Category)
├── tags (M2M: Tag)
├── views_count, likes_count, comments_count
└── status (draft, published, archived)

UserInteraction
├── user (FK: User)
├── post (FK: BlogPost)
├── interaction_type (view, like, comment, share)
├── timestamp (indexed)
├── session_id, ip_address, user_agent
└── [Used for real-time tracking]

ActivityLog
├── log_type (user_signup, post_published, etc.)
├── user, post
├── description, metadata (JSON)
└── timestamp (indexed for real-time queries)

Category, Tag, Comment, UserProfile
[Additional models for platform features]
```

### Analytics Models

```
DailyAnalytics
├── date (unique, indexed)
├── total_views, unique_viewers
├── total_likes, total_comments, total_shares
├── new_users, active_users
└── posts_published

CategoryAnalytics
├── category, date
├── views, likes, comments, shares
├── engagement_rate
└── [Category-wise performance]

PostAnalytics
├── post (OneToOne)
├── total_views, unique_viewers, avg_time_on_page
├── bounce_rate, engagement_rate
├── traffic_sources, geographic_data, device_analytics
└── [Fine-grained post metrics]

UserEngagementMetrics
├── user (OneToOne)
├── total_posts_read, avg_reading_time
├── total_likes_given, total_comments_written
├── engagement_score
└── [User behavior analysis]
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- PostgreSQL 13+ (or SQLite for development)
- Redis (optional, for caching)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/blog-platform.git
cd blog-platform
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Database setup**
```bash
python manage.py migrate
```

6. **Create superuser**
```bash
python manage.py createsuperuser
```

7. **Seed sample data** (optional)
```bash
pip install Faker
python manage.py seed_data --users 10 --posts 50 --comments 200
```

8. **Run analytics pipeline**
```bash
python manage.py run_analytics
```

9. **Start development server**
```bash
python manage.py runserver
```

Visit `http://localhost:8000/admin/` to access the admin panel.

## 📚 API Documentation

### REST Endpoints

#### Blog Posts
```
GET    /api/blog-posts/                 # List all posts
GET    /api/blog-posts/{id}/            # Get specific post
POST   /api/blog-posts/                 # Create post (auth required)
PUT    /api/blog-posts/{id}/            # Update post
DELETE /api/blog-posts/{id}/            # Delete post

# Custom Actions
POST   /api/blog-posts/{id}/view/       # Record view
POST   /api/blog-posts/{id}/like/       # Like post
GET    /api/blog-posts/{id}/engagement_stats/
GET    /api/blog-posts/trending/        # Get trending posts
GET    /api/blog-posts/by_category/     # Filter by category
GET    /api/blog-posts/top_authors/     # Top authors
```

#### Categories
```
GET    /api/categories/                 # List categories
GET    /api/categories/{id}/posts/      # Posts in category
```

#### Tags
```
GET    /api/tags/                       # List tags
```

#### Comments
```
GET    /api/comments/                   # List comments
POST   /api/comments/                   # Create comment
GET    /api/comments/by_post/           # Comments for post
```

#### Analytics
```
GET    /api/analytics/daily/            # Daily analytics
GET    /api/analytics/daily/current_week/
GET    /api/analytics/daily/summary/
GET    /api/analytics/categories/       # Category analytics
GET    /api/analytics/categories/top_categories/
GET    /api/analytics/posts/            # Post analytics
GET    /api/analytics/posts/top_posts/
GET    /api/analytics/posts/highest_engagement/
GET    /api/analytics/users/            # User engagement
GET    /api/analytics/users/top_readers/
```

#### Activity Logs
```
GET    /api/activity-logs/              # All activities
GET    /api/activity-logs/recent/       # Recent activities
```

### Query Parameters

```
# Pagination
?page=1
?page_size=20

# Filtering & Search
?search=django
?search=technology

# Ordering
?ordering=-published_at
?ordering=-views_count

# Analytics
?days=30  # For analytics endpoints
?hours=24 # For activity logs
```

## 📊 Analytics Pipeline

The analytics pipeline automatically aggregates data to provide insights:

```python
from analytics.pipelines import AnalyticsPipeline

# Run manually (usually scheduled as periodic task)
AnalyticsPipeline.run_pipeline()
```

**What it calculates:**
- Daily engagement metrics
- Category performance
- Individual post analytics
- User engagement scores
- Trending content identification

## 🔐 Security Features

- ✅ CSRF protection
- ✅ CORS configuration
- ✅ Password hashing
- ✅ User authentication & permissions
- ✅ Rate limiting ready
- ✅ Input validation
- ✅ SQL injection prevention (ORM)

## ⚙️ Configuration

### Environment Variables (.env)
```
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_NAME=blog_platform
DATABASE_USER=postgres
DATABASE_PASSWORD=password
DATABASE_HOST=localhost
REDIS_URL=redis://localhost:6379/0
```

### PostgreSQL Setup (Optional)
```bash
# Create database
createdb blog_platform

# Update .env with credentials
# Run migrations
python manage.py migrate
```

## 📦 Data Export

Export analytics for reports:

```python
from analytics.pipelines import DataExporter

# Export daily analytics
data = DataExporter.export_daily_analytics(days=30)

# Export top posts
top_posts = DataExporter.export_top_posts(limit=10)

# Export user engagement
engagement = DataExporter.export_user_engagement(limit=10)
```

## 🎨 Styling & UI

Beautiful, modern UI with:
- Responsive design (mobile-first)
- Modern color scheme with gradients
- Smooth animations and transitions
- Card-based layouts
- Grid system for flexible layouts
- Dark mode ready

CSS Features:
- 🎨 Primary color: #6366f1 (Indigo)
- 🎯 Accent color: #ec4899 (Pink)
- 📱 Mobile responsive
- ♿ Accessible components

## 🧪 Testing

```bash
# Run tests
python manage.py test

# With coverage
pip install coverage
coverage run --source='.' manage.py test
coverage report
```

## 📈 Performance Optimization

- Database indexing on timestamp and foreign keys
- Query optimization (select_related, prefetch_related)
- Pagination for list endpoints
- Caching ready (Redis)
- Efficient aggregation queries

## 🚢 Deployment

### Using Gunicorn
```bash
pip install gunicorn
gunicorn blog_platform.wsgi:application --bind 0.0.0.0:8000
```

### Using Docker (Optional)
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "blog_platform.wsgi:application"]
```

### Production Checklist
- [ ] Set DEBUG=False
- [ ] Update ALLOWED_HOSTS
- [ ] Use environment variables for secrets
- [ ] Configure PostgreSQL database
- [ ] Set up Redis for caching
- [ ] Configure email backend
- [ ] Set up static files serving
- [ ] Use HTTPS
- [ ] Configure CORS properly
- [ ] Set up monitoring & logging

## 📚 API Examples

### Create a Blog Post
```bash
curl -X POST http://localhost:8000/api/blog-posts/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My First Post",
    "slug": "my-first-post",
    "content": "This is my first blog post",
    "excerpt": "A brief introduction",
    "category": 1,
    "tags": [1, 2, 3],
    "status": "published"
  }'
```

### Get Trending Posts
```bash
curl http://localhost:8000/api/blog-posts/trending/
```

### Get Analytics Summary
```bash
curl http://localhost:8000/api/analytics/daily/summary/
```

### Record a View
```bash
curl -X POST http://localhost:8000/api/blog-posts/{id}/view/
```

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write/update tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Your Name**
- GitHub: [@yourusername](https://github.com/yourusername)
- Email: your.email@example.com

## 🙏 Acknowledgments

- Django Team for the amazing framework
- Django REST Framework for powerful API
- PostgreSQL for robust database
- All contributors and users

## 📞 Support

For support, email support@example.com or open an issue on GitHub.

## 🔮 Roadmap

- [ ] Real-time notifications with WebSockets
- [ ] Advanced search with Elasticsearch
- [ ] User notifications system
- [ ] Social features (follow, recommendations)
- [ ] Content recommendation engine
- [ ] Advanced analytics dashboards (Chart.js/D3.js)
- [ ] Admin dashboard UI
- [ ] Mobile app (React Native)
- [ ] SEO optimization tools
- [ ] API rate limiting per user

---

**Made with ❤️ by developers, for developers**
