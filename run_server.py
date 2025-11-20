#!/usr/bin/env python3
"""
Simple script to run the CyberHub platform
"""
import os
import sys
import subprocess

def run_migrations():
    """Run Django migrations"""
    print("Running migrations...")
    subprocess.run([sys.executable, "manage.py", "makemigrations"], check=True)
    subprocess.run([sys.executable, "manage.py", "migrate"], check=True)

def create_superuser():
    """Create superuser if it doesn't exist"""
    print("Creating superuser...")
    try:
        subprocess.run([
            sys.executable, "manage.py", "shell", "-c",
            "from django.contrib.auth.models import User; "
            "User.objects.create_superuser('admin', 'admin@example.com', 'admin123') "
            "if not User.objects.filter(username='admin').exists() else None"
        ], check=True)
        print("Superuser 'admin' created with password 'admin123'")
    except subprocess.CalledProcessError:
        print("Superuser already exists or creation failed")

def populate_sample_data():
    """Populate sample data"""
    print("Populating sample data...")
    try:
        subprocess.run([sys.executable, "manage.py", "populate_sample_data"], check=True)
    except subprocess.CalledProcessError:
        print("Sample data population failed or already exists")

def run_server():
    """Run the development server"""
    print("Starting development server...")
    subprocess.run([sys.executable, "manage.py", "runserver", "0.0.0.0:8000"])

if __name__ == "__main__":
    print("=== CyberHub Platform Setup ===")
    
    # Set environment variable for development
    os.environ.setdefault('DJANGO_SECRET_KEY', 'dev-secret-key-change-in-production')
    
    try:
        run_migrations()
        create_superuser()
        populate_sample_data()
        run_server()
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)