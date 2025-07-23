
---
# 🏨 Restaurant Reservation System

This project is for a restaurant table reservation system. It uses **Django** for admin and database management, and **FastAPI** (with SQLAlchemy) for a modern REST API layer with JWT authentication.

---

## 📁 Project Structure

```
Root/
├── db.sqlite3
├── manage.py
├── requirements.txt
├── fastapi_backend/
│   ├── database.py         # SQLAlchemy DB setup
│   ├── main.py             # FastAPI app instance & router includes
│   ├── models.py           # SQLAlchemy models (Table, Reservation, User)
│   ├── schemas.py          # Pydantic schemas
│   ├── routes/
│   │   ├── auth.py         # JWT auth endpoints
│   │   ├── bookings.py     # Book, cancel, list, update reservations, tables
│   │   ├── protected.py    # Protected test endpoints
│   │   └── test.py         # Test endpoints
│   └── utils/
│       ├── deps.py         # Dependency functions (DB, user)
│       └── jwt.py          # JWT utility functions
├── project/                # Django project (admin, settings, urls, wsgi)
├── reservations/           # Django app: reservations
├── tables/                 # Django app: tables
├── users/                  # Django app: users
├── static/                 # Static files (CSS)
└── templates/              # Django templates
```

---

## ⚙️ Models Overview

### `User`

* Django’s built-in user model (used for admin and linking to reservations)
* FastAPI/SQLAlchemy user model for API authentication

### `Table`

| Field       | Type    | Notes                      |
|-------------|---------|----------------------------|
| `id`        | Integer | Primary key (auto)         |
| `number`    | Integer | Unique table number        |
| `capacity`  | Integer | Max number of guests       |

### `Reservation`

| Field        | Type       | Notes                                  |
|--------------|------------|----------------------------------------|
| `id`         | Integer    | Primary key (auto)                     |
| `user_id`    | Integer    | The user who made the reservation      |
| `table_id`   | Integer    | The reserved table                     |
| `date`       | String     | Date of the reservation (YYYY-MM-DD)   |
| `time`       | String     | Time of the reservation (HH:MM:SS)     |
| `guests`     | Integer    | Number of guests                       |

- A table can only be booked once per 30-minute time block.
- Reservations are user-specific and require authentication for API access.

---

## 🌐 API Endpoints (FastAPI)

**Base URL:** `http://localhost:8001`

### Authentication

- `POST /auth/token/` — Get JWT token via username/password.

---

### Public Endpoints

- `GET /tables/` — List all tables.
- `GET /tables/available/?date=YYYY-MM-DD&time=HH:MM:SS` — List tables available for a given date and time.

---

### Protected Endpoints (Require `Authorization: Bearer <token>`)

- `POST /book/` — Book a table.
- `DELETE /cancel/{reservation_id}/` — Cancel a reservation.
- `GET /reservations/` — List your reservations.
- `GET /reservations/{reservation_id}/` — Get details of your reservation.
- `PUT /reservations/{reservation_id}/` — Update your reservation (date, time, guests, table). Checks for slot conflicts.
- `GET /users/me/` — Get current user info.

---

## ⚙️ Setup Instructions

```bash
# 1. Clone the repository and cd into it

# 2. Set up virtual environment
python -m venv .venv
.venv\Scripts\activate  # On Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Django setup (for admin panel)
python manage.py migrate
python manage.py createsuperuser

# 5. Run the servers

# Django Admin & ORM (Port 8000)
python manage.py runserver

# FastAPI API Layer (Port 8001)
uvicorn fastapi_backend.main:app --reload --port 8001
```

---

## 🔑 Notes

* JWT token must be sent in `Authorization: Bearer <token>` header for all protected endpoints.
* Admin panel available at `http://localhost:8000/admin/` for managing users, tables, and reservations.
* The FastAPI backend uses the same database as Django (SQLite by default).

