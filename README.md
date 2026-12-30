# SocialHub

SocialHub is a responsive, Instagram-inspired community app built as a CodeAlpha full-stack development internship project. Members can share photo posts, follow people, and keep up with a chronological feed.

## Features

- Username and password registration/login, required unique email, and POST-only logout
- Profile pages with editable bio and profile photo
- Create, edit, delete, and view posts with up to 5 images per post (5 MB per image)
- Chronological feed containing your posts and posts by accounts you follow, with 10 posts per page
- Like/unlike with a database uniqueness constraint
- Add comments; comment authors and post authors can remove them
- Follow/unfollow with duplicate and self-follow constraints
- Username search
- Django admin for users, profiles, posts, images, likes, comments, and follows
- Responsive HTML/CSS interface with small JavaScript enhancements for menus, photo galleries, upload checks, and confirmations

## Technology stack

- Python 3.12+
- Django 6.0
- Django templates, HTML, CSS, and vanilla JavaScript
- SQLite for local development
- PostgreSQL for production, with psycopg
- Pillow for image validation; WhiteNoise for production static assets

## Installation

Create and activate a virtual environment, then install the development dependencies:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements/development.txt
```

Python 3.12 or newer is required by the selected Django release. SQLite is included with Python.

## Environment configuration

Development runs with `config.settings.development`, DEBUG enabled, localhost allowed, and SQLite at `db.sqlite3`. A local-only fallback secret is provided for development. To override it, set `DJANGO_SECRET_KEY` in your shell. `.env.example` documents the variable; Django does not load `.env` files automatically.

Production uses `config.settings.production` and requires these environment variables:

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Secret key; keep it out of source control |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames |
| `POSTGRES_DB` | Database name (default `socialhub`) |
| `POSTGRES_USER` | Database user (default `socialhub`) |
| `POSTGRES_PASSWORD` | Database password |
| `POSTGRES_HOST` | Database host (default `localhost`) |
| `POSTGRES_PORT` | Database port (default `5432`) |

Install production dependencies with `python -m pip install -r requirements/production.txt`. Production settings require HTTPS and secure session/CSRF cookies. Set `DJANGO_SETTINGS_MODULE=config.settings.production` for production commands and the deployed process.

## Database setup and running locally

```sh
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/> for the app and <http://127.0.0.1:8000/admin/> for Django admin. Uploaded media is stored under `media/` during development and should use persistent storage in a deployed environment.

## Tests and checks

Run the automated unit and integration suite, Django checks, and migration drift check:

```sh
python manage.py test
python manage.py check
python manage.py makemigrations --check --dry-run
```

The suite covers authentication, profile editing, post CRUD and uploads, like/comment behavior, follow/search behavior, feed membership and ordering, pagination, authorization, and CSRF.

## Screenshots

Screenshots can be added here after running the application. Suggested captures: landing page, feed, profile, create-post form, and mobile layout.

## Project structure

```text
apps/
  accounts/       Custom user model, registration, login, logout
  core/           Landing page, feed, user search
  posts/          Posts, image uploads, likes, comments
  profiles/       Profile model, editing, profile pages
  relationships/  Follow model and follow actions
config/
  settings/       Shared, development, and production settings
templates/        Shared layout and feature templates
static/           CSS and vanilla JavaScript
requirements/     Development and production dependency lists
manage.py         Django management entry point
```
