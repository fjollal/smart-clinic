
# Smart Clinic

Appointment Management System for clinics.

## User roles

- Patient
- Doctor
- Admin

## Technology stack

- Next.js
- TypeScript
- Tailwind CSS
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Playwright
- Pytest

## Backend API

The frontend proxies API requests through `/backend` to the FastAPI backend at
`http://localhost:8000` by default. Set `BACKEND_URL` in the frontend server
environment to the backend's reachable URL when it runs on another host. In
development, LAN origins in the `192.168.x.x` range are allowed by Next.js.
