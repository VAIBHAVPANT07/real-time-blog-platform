# Deployment Guide - Real-Time Blog Platform

This guide covers deploying the Blog Platform to production.

## Pre-Deployment Checklist

- [ ] Set `DEBUG = False` in settings.py
- [ ] Set a strong `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS` with your domain
- [ ] Set up PostgreSQL database
- [ ] Set up Redis for caching
- [ ] Configure email backend
- [ ] Set up AWS S3 or CDN for static files
- [ ] Configure logging
- [ ] Set up SSL/HTTPS
- [ ] Configure backups
- [ ] Test thoroughly in staging environment

## Environment Variables

Create a `.env` file with production values:

```bash
# Django
DEBUG=False
SECRET_KEY=your-super-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_ENGINE=django.db.backends.postgresql
DATABASE_NAME=blog_platform
DATABASE_USER=postgres
DATABASE_PASSWORD=your-db-password
DATABASE_HOST=db-host.example.com
DATABASE_PORT=5432

# Redis
REDIS_URL=redis://redis-cache.example.com:6379/0

# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# AWS S3 (Optional)
USE_S3=True
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_STORAGE_BUCKET_NAME=your-bucket
AWS_S3_REGION_NAME=us-east-1
```

## Option 1: Deploy with Docker & Docker Compose

### Prerequisites
- Docker
- Docker Compose

### Steps

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/blog-platform.git
cd blog-platform
```

2. **Create .env file**
```bash
cp .env.example .env
# Edit .env with production values
```

3. **Build and start containers**
```bash
docker-compose up -d
```

4. **Run migrations**
```bash
docker-compose exec web python manage.py migrate
```

5. **Create superuser**
```bash
docker-compose exec web python manage.py createsuperuser
```

6. **Seed data (optional)**
```bash
docker-compose exec web python manage.py seed_data
```

## Option 2: Deploy with Gunicorn & Nginx

### Prerequisites
- Python 3.8+
- PostgreSQL
- Redis
- Nginx

### Steps

1. **SSH into server**
```bash
ssh user@your-server.com
```

2. **Clone and setup**
```bash
git clone https://github.com/yourusername/blog-platform.git
cd blog-platform
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Create .env file**
```bash
cp .env.example .env
# Edit with production values
sudo nano .env
```

4. **Run migrations**
```bash
python3 manage.py migrate
python3 manage.py createsuperuser
python3 manage.py collectstatic --noinput
```

5. **Create Gunicorn systemd service**

Create `/etc/systemd/system/blog-platform.service`:
```ini
[Unit]
Description=Blog Platform Gunicorn Application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/home/user/blog-platform
Environment="PATH=/home/user/blog-platform/venv/bin"
ExecStart=/home/user/blog-platform/venv/bin/gunicorn \
    --workers 4 \
    --worker-class sync \
    --bind unix:/run/gunicorn.sock \
    blog_platform.wsgi:application

[Install]
WantedBy=multi-user.target
```

Start the service:
```bash
sudo systemctl start blog-platform
sudo systemctl enable blog-platform
```

6. **Create Celery Worker service**

Create `/etc/systemd/system/blog-celery.service`:
```ini
[Unit]
Description=Blog Platform Celery Worker
After=network.target

[Service]
Type=forking
User=www-data
Group=www-data
WorkingDirectory=/home/user/blog-platform
Environment="PATH=/home/user/blog-platform/venv/bin"
ExecStart=/home/user/blog-platform/venv/bin/celery -A blog_platform worker \
    --loglevel=info \
    --logfile=/var/log/celery/worker.log \
    --pidfile=/var/run/celery/worker.pid

[Install]
WantedBy=multi-user.target
```

Start the service:
```bash
sudo systemctl start blog-celery
sudo systemctl enable blog-celery
```

7. **Configure Nginx**

Create `/etc/nginx/sites-available/blog-platform`:
```nginx
upstream blog_platform {
    server unix:/run/gunicorn.sock fail_timeout=0;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    client_max_body_size 10M;

    location /static/ {
        alias /home/user/blog-platform/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        alias /home/user/blog-platform/media/;
        expires 7d;
    }

    location / {
        proxy_pass http://blog_platform;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/blog-platform /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Option 3: Deploy to Heroku

### Prerequisites
- Heroku CLI installed
- Heroku account

### Steps

1. **Create Procfile**
```bash
cat > Procfile << EOF
web: gunicorn blog_platform.wsgi
worker: celery -A blog_platform worker -l info
EOF
```

2. **Create runtime.txt**
```bash
echo "python-3.11.0" > runtime.txt
```

3. **Initialize Heroku app**
```bash
heroku create your-app-name
heroku addons:create heroku-postgresql:standard-0
heroku addons:create heroku-redis:premium-0
```

4. **Set environment variables**
```bash
heroku config:set DEBUG=False
heroku config:set SECRET_KEY=your-secret-key
# ... set other env vars
```

5. **Deploy**
```bash
git push heroku master
heroku run python manage.py migrate
heroku run python manage.py createsuperuser
```

## Post-Deployment

### Health Checks
```bash
curl https://yourdomain.com/api/blog-posts/
```

### Monitor Logs
```bash
# Docker
docker-compose logs -f web

# Systemd
journalctl -u blog-platform -f

# Heroku
heroku logs -t
```

### Backups

#### PostgreSQL
```bash
pg_dump -U postgres blog_platform > backup.sql
```

#### Media Files (S3)
S3 handles automatic backups - no action needed

## Performance Optimization

### Caching
All analytics queries are cached via Redis:
```python
CACHE_TIMEOUT = 3600  # 1 hour
```

### Database Optimization
- Indexes on timestamp and foreign keys
- Query optimization with select_related and prefetch_related

### CDN Setup
Configure CloudFlare or AWS CloudFront for static files:
- Static files: `/static/`
- Media files: `/media/`
- API routes: not cacheable

## Monitoring & Alerting

### Setup Sentry for error tracking
```bash
pip install sentry-sdk
```

In settings.py:
```python
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[DjangoIntegration()],
    traces_sample_rate=1.0,
)
```

### Setup Application Performance Monitoring (APM)
- New Relic
- DataDog
- Elastic APM

## Troubleshooting

### Database Connection Issues
```bash
# Test connection
psql -h database.example.com -U postgres -d blog_platform
```

### Redis Connection Issues
```bash
# Test connection
redis-cli -h redis.example.com ping
```

### Static Files Not Loading
```bash
python manage.py collectstatic --noinput --clear
```

### Permission Issues
```bash
sudo chown -R www-data:www-data /home/user/blog-platform
```

## Support

For deployment issues, contact your DevOps team or refer to Django deployment documentation.
