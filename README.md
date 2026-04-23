# Task Manager API 🗂️

A production-ready RESTful API built with **Flask + PostgreSQL** featuring JWT authentication, full task CRUD, filtering, pagination, and Swagger docs.

> **Live API:** `https://your-app.onrender.com` — replace after deploying  
> **Swagger Docs:** `https://your-app.onrender.com/docs`

---

## Features

- 🔐 JWT Auth — register, login, refresh tokens
- ✅ Full Task CRUD — create, read, update, delete
- 🏷️ Priorities — `low` `medium` `high` `urgent`
- 📋 Statuses — `todo` `in_progress` `done` `archived`
- 📅 Due dates with overdue detection
- 📊 Statistics endpoint
- 🔍 Filter, sort & paginate results
- 📖 Swagger UI at `/docs`
- 🔒 User isolation — users only see their own tasks
- 🧪 Test suite with pytest

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | Flask 3.0 |
| Database | PostgreSQL |
| ORM | SQLAlchemy + Flask-Migrate |
| Auth | JWT (Flask-JWT-Extended) |
| Server | Gunicorn |
| Docs | Swagger UI / OpenAPI 3.0 |

---

## Project Structure

```
task-manager-api/
├── app/
│   ├── __init__.py          # App factory
│   ├── config.py            # Dev/test/prod configs
│   ├── models/
│   │   ├── user.py
│   │   └── task.py
│   ├── routes/
│   │   ├── auth.py          # /api/auth/*
│   │   ├── tasks.py         # /api/tasks/*
│   │   └── users.py         # /api/users/*
│   ├── utils/
│   │   └── validators.py
│   └── static/
│       └── swagger.json
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   └── test_tasks.py
├── run.py
├── requirements.txt
├── Procfile
├── render.yaml
├── pytest.ini
└── .env.example
```

---

## Getting Started

### 1. Clone & install

```bash
git clone https://github.com/YOUR_USERNAME/task-manager-api.git
cd task-manager-api
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your database credentials
```

### 3. Set up the database

```bash
createdb taskmanager_dev
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 4. Run

```bash
python run.py
# API running at http://localhost:5000
# Swagger docs at http://localhost:5000/docs
```

---

## API Reference

### Auth

| Method | Endpoint | Auth |
|--------|----------|------|
| POST | `/api/auth/register` | ❌ |
| POST | `/api/auth/login` | ❌ |
| POST | `/api/auth/refresh` | 🔄 Refresh token |
| GET | `/api/auth/me` | ✅ |

### Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tasks` | List tasks (filter/sort/paginate) |
| POST | `/api/tasks` | Create task |
| GET | `/api/tasks/stats` | Statistics |
| GET | `/api/tasks/{id}` | Get one task |
| PATCH | `/api/tasks/{id}` | Update task |
| DELETE | `/api/tasks/{id}` | Delete task |

---

## Example Requests

```bash
# Register
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "johndoe", "email": "john@example.com", "password": "Secret123"}'

# Create a task
curl -X POST http://localhost:5000/api/tasks \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Deploy the API", "priority": "high", "due_date": "2025-12-31T23:59:59"}'

# Filter tasks
curl "http://localhost:5000/api/tasks?status=todo&priority=high&sort_by=due_date" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Running Tests

```bash
createdb taskmanager_test
pytest tests/ -v
```

---

## Deploy to Render (Free)

1. Push this repo to GitHub
2. Go to [render.com](https://render.com) → New → Blueprint
3. Connect your repo — Render reads `render.yaml` automatically
4. Click Apply — database + web service deploy automatically ✅

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `SECRET_KEY` | Flask secret key |
| `JWT_SECRET_KEY` | JWT signing key |
| `DATABASE_URL` | PostgreSQL connection string |
| `FLASK_ENV` | `development` or `production` |
