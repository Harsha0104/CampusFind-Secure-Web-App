# CampusFind

Secure campus **Lost & Found** web application for the NCI Secure Web Development CA.

Students post lost or found items (CRUD). Admins oversee all listings and update status. Built with **Python**, **Flask**, and **SQLite**.

## Features

- User registration and login
- Roles: **student** and **admin**
- Full CRUD for lost/found listings
- Search and filter by text, category, and status
- Admin panel for users and listing status control

## Security controls

- Password hashing (Werkzeug)
- CSRF protection on state-changing forms (Flask-WTF)
- Parameterized ORM queries (SQLAlchemy) against SQL injection
- Role-based access control and ownership checks
- HttpOnly + SameSite session cookies
- Secret key from environment or a generated local file (not hardcoded in source)
- Server-side input validation
- Generic login failure messages
- Safe post-login redirects
- Security response headers (CSP, X-Frame-Options, and related)
- Jinja2 auto-escaping against XSS

## Project structure

```text
campusfind/
  __init__.py          # App factory
  extensions.py        # SQLAlchemy, LoginManager, CSRF
  models.py            # User + Item models
  forms.py             # WTForms with validation
  auth.py              # Register / login / logout
  items.py             # Listing CRUD + dashboard
  admin_routes.py      # Admin-only panel
  security.py          # RBAC helpers + headers + safe redirects
  templates/           # Jinja2 views
  static/css/          # Styles
config.py
run.py
seed.py                # Create local demo users (passwords not in source)
requirements.txt
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Create demo users + sample listings (prints passwords once)
python seed.py --with-samples \
  --admin-password 'AdminPass123!' \
  --student-password 'StudentPass123!'

python run.py
```

Open [http://127.0.0.1:5055](http://127.0.0.1:5055).

### Optional environment variables

| Variable | Purpose |
|----------|---------|
| `SECRET_KEY` | Session signing key (otherwise generated into `instance/.secret_key`) |
| `PORT` | Default `5055` |
| `DATABASE_URL` | Override SQLite path |
| `SESSION_COOKIE_SECURE=1` | Enable Secure cookie flag behind HTTPS |
| `FLASK_DEBUG=1` | Enable Flask debug mode (off by default) |

## Demo accounts (after running seed.py)

| Username | Role | Notes |
|----------|------|-------|
| `admin` | admin | Password is whatever you passed to `--admin-password` |
| `student` | student | Password is whatever you passed to `--student-password` |

You can also register new student accounts from the UI.

## Usage

1. Sign in as student or register a new account.
2. Create a lost/found listing from **New listing**.
3. Edit or delete your own listings from the detail page.
4. Sign in as **admin** to open `/admin`, review users, and change listing status.

## Testing notes for the CA report

- Functional: register, login, CRUD, role boundaries (student gets 403 on `/admin`).
- SAST: `pip install bandit && bandit -r campusfind`
- SQL injection demo: try `' OR 1=1--` in login/search; ORM treats it as data.

## Stack

- Python 3.12+
- Flask, Flask-Login, Flask-WTF, Flask-SQLAlchemy
- SQLite
