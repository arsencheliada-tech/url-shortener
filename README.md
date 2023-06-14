# URL Shortener

Short links with custom aliases, an expiry date, a QR code and click analytics.

**Stack:** FastAPI · SQLAlchemy 2 · PostgreSQL (SQLite for local dev and tests) · React 19 + TypeScript + Vite · Docker Compose · pytest

## Features

- Create a short link with a random 6-character code or your own alias
- Optional expiry date: an expired link returns `410 Gone`
- Redirect `GET /{code}` with click tracking (time, referrer, user agent)
- Stats per link: total clicks, clicks per day, top referrers
- QR code as PNG for every link
- Validation: URL format, alias format, reserved words (`api`, `docs`, ...), duplicate aliases (`409`)

## Run with Docker

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- API + Swagger: http://localhost:8000/docs

## Run locally

```bash
# backend
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# frontend (second terminal)
cd frontend
npm install
npm run dev
```

## Tests

```bash
cd backend
pytest
```

## API

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/links` | Create a link: `{ "url", "alias"?, "expires_at"? }` |
| `GET` | `/api/links` | All links with click counts |
| `GET` | `/api/links/{code}/stats` | Clicks per day and top referrers |
| `GET` | `/api/links/{code}/qr` | QR code (PNG) |
| `DELETE` | `/api/links/{code}` | Delete a link |
| `GET` | `/{code}` | Redirect to the target URL |

## Design notes

- Codes are generated with `secrets` over 62 characters: 62^6 ≈ 56 billion combinations, collisions are checked against the DB.
- Clicks are stored as separate rows, so any stats (by day, by referrer, by browser) can be built later without migrations.
- Business logic lives in `service.py`; routes in `main.py` only translate it to HTTP.
- Tests use an in-memory SQLite database via a dependency override, so they need no running Postgres.

## Author

Arsen Cheliada
