# SchoolGrades - Django School Management System

A comprehensive Django-based school management system for tracking student grades, generating reports, and managing academic records.

## Features

- Student grade management
- PDF report generation
- Class ranking system
- Admin dashboard
- Student profiles and login

## Local Development Setup

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```
3. Activate the virtual environment:
   - Windows: `.venv\Scripts\activate`
   - Linux/Mac: `source .venv/bin/activate`
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Run migrations:
   ```bash
   python manage.py migrate
   ```
6. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```
7. Run the development server:
   ```bash
   python manage.py runserver
   ```

## Railway Deployment

This project is configured for easy deployment on Railway:

### Required Files for Railway Deployment

- `requirements.txt` - Python dependencies
- `runtime.txt` - Python version specification
- `Procfile` - Web process definition
- `railway.json` - Railway-specific configuration
- `.env.example` - Environment variables template

### Deployment Steps

1. Connect your GitHub repository to Railway
2. Railway will automatically detect the Python/Django project
3. Set the following environment variables in Railway:
   - `DJANGO_SECRET_KEY`: A secure random key
   - `DJANGO_DEBUG`: Set to `False` for production
4. Railway will automatically provide `DATABASE_URL` for PostgreSQL
5. Deploy and your app will be live!

### Environment Variables

- `DJANGO_SECRET_KEY`: Secret key for Django (required)
- `DJANGO_DEBUG`: Set to `False` in production (optional, defaults to True)
- `DATABASE_URL`: PostgreSQL connection string (provided by Railway)

## Technologies Used

- Django 6.0
- PostgreSQL (production) / SQLite (development)
- WeasyPrint for PDF generation
- WhiteNoise for static files
- Gunicorn for WSGI server