# CarDoc Management System

A Django-based web application for managing vehicle records and generating documents (PDFs) from customisable templates.

## Features

- **Vehicle Records** — Create, view, edit, and delete vehicle records with full audit trail
- **Document Generation** — Generate PDFs from HTML templates populated with record data
- **User Management** — Role-based access control (Admin, Manager, Viewer) with audit logging
- **REST API** — Full DRF-powered API for all resources
- **Bootstrap 5 UI** — Clean, responsive interface

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 5.x |
| Database | SQLite (dev) |
| PDF Engine | xhtml2pdf |
| API | Django REST Framework |
| Frontend | Bootstrap 5.3 + Bootstrap Icons |
| Auth | Django custom User model |

## Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/your-username/CarDocManagement.git
cd CarDocManagement
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set a strong `DJANGO_SECRET_KEY`. You can generate one with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Create a superuser

```bash
python manage.py createsuperuser
```

### 7. Run the development server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` and log in.

## Project Structure

```
CarDocManagement/
├── accounts/        # Custom User model, auth views, audit log
├── config/          # Django settings, root URLs
├── documents/       # Document template management & PDF generation
├── records/         # Vehicle record CRUD
├── static/          # CSS / JS assets
├── templates/       # HTML templates
├── .env.example     # Environment variable template
├── manage.py
└── requirements.txt
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/api/records/` | List / create vehicle records |
| GET/PUT/DELETE | `/api/records/<ref>/` | Retrieve / update / delete a record |
| GET/POST | `/api/documents/templates/` | List / create document templates |
| GET/PUT/DELETE | `/api/documents/templates/<id>/` | Template detail |
| GET | `/api/documents/generated/` | List generated documents |
| GET | `/api/documents/generated/<id>/` | Generated document detail |
| GET/POST | `/api/accounts/users/` | List / create users (admin only) |
| GET/PUT/DELETE | `/api/accounts/users/<id>/` | User detail (admin only) |

## Generating a Document

1. Go to **Document Templates** → create a template by uploading an HTML file
2. Open a **Vehicle Record** → click **Generate Document**
3. Select a template, fill in any extra fields, and click **Generate PDF**
4. Preview online or **Download PDF**

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DJANGO_SECRET_KEY` | *(required)* | Django secret key |
| `DJANGO_DEBUG` | `True` | Set to `False` in production |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated allowed hosts |

## Production Checklist

- [ ] Set `DJANGO_DEBUG=False`
- [ ] Set a strong `DJANGO_SECRET_KEY`
- [ ] Set `DJANGO_ALLOWED_HOSTS` to your domain
- [ ] Switch to PostgreSQL (update `DATABASES` in `settings.py`)
- [ ] Run `python manage.py collectstatic`
- [ ] Serve with gunicorn + nginx (or similar)
- [ ] Set up proper media file storage (S3 or equivalent)

## License

MIT
