#!/bin/bash

# Blog Platform Setup Script
# This script helps set up the Real-Time Blog Platform

echo "======================================"
echo "Real-Time Blog Platform Setup"
echo "======================================"
echo ""

# Check Python version
echo "✓ Checking Python version..."
python3 --version

# Create virtual environment
echo ""
echo "✓ Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo ""
echo "✓ Installing dependencies..."
pip install -r requirements.txt

# Create .env file
echo ""
echo "✓ Creating .env file from template..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "   → Edit .env with your configuration"
fi

# Run migrations
echo ""
echo "✓ Running migrations..."
python3 manage.py migrate

# Create superuser
echo ""
echo "✓ Creating superuser..."
python3 manage.py createsuperuser

# Seed sample data (optional)
echo ""
read -p "Do you want to seed sample data? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Seeding data..."
    python3 manage.py seed_data --users 10 --posts 50 --comments 200
fi

# Run analytics pipeline
echo ""
echo "✓ Running analytics pipeline..."
python3 manage.py run_analytics

echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Edit .env file with your configuration"
echo "3. Run server: python3 manage.py runserver"
echo "4. Visit: http://localhost:8000/admin/"
echo ""
echo "API Documentation: http://localhost:8000/api/"
echo ""
