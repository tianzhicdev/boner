# Daily Digest Service

A web service that allows users to subscribe to daily AI-generated digests. Users provide an email, a prompt describing what content they want, and a preferred delivery time. The system searches the web daily using xAI's API, generates a summary, and emails it to the user.

## Tech Stack

- **Frontend**: React (Vite)
- **Backend**: Flask (Python 3.11+)
- **Database**: PostgreSQL
- **Background Jobs**: APScheduler (in-process scheduler)
- **AI/Search**: xAI SDK (`xai-sdk`)
- **Email**: Resend (`resend`)
- **Deployment**: Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose
- xAI API key (for content generation)
- Resend API key (for email delivery)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd daily-digest
```

2. Copy the environment template and configure:
```bash
cp .env.example .env
# Edit .env with your API keys and settings
```

3. Start the services:
```bash
docker-compose up -d --build
```

4. Access the application at `http://localhost`

### Development

For local development without Docker:

1. Start PostgreSQL:
```bash
docker-compose up -d db
```

2. Run the backend:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
flask run --reload
```

3. Run the frontend:
```bash
cd frontend
npm install
npm run dev
```

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   React     │────▶│   Flask     │────▶│  PostgreSQL │
│   Frontend  │     │   API       │     │             │
└─────────────┘     └──────┬──────┘     └─────────────┘
                          │
                          │ (same process)
                          ▼
                   ┌─────────────┐
                   │ APScheduler │
                   │  (Worker)   │
                   └──────┬──────┘
                          │
              ┌───────────┴───────────┐
              ▼                       ▼
        ┌─────────┐             ┌─────────┐
        │  xAI    │             │ Resend  │
        │  API    │             │  Email  │
        └─────────┘             └─────────┘
```

## API Endpoints

### `POST /api/subscriptions`
Create a new subscription.

```json
{
    "email": "user@example.com",
    "prompt": "Bitcoin price movements, Fed policy updates, and major tech earnings",
    "send_time": "09:00",
    "timezone": "America/New_York"
}
```

### `GET /api/subscriptions/:id`
Get subscription details.

### `DELETE /api/subscriptions/:id`
Unsubscribe.

### `GET /api/timezones`
Get list of available timezones.

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DB_PASSWORD` | PostgreSQL password | Yes |
| `XAI_API_KEY` | xAI API key for content generation | Yes |
| `RESEND_API_KEY` | Resend API key for email delivery | Yes |
| `APP_URL` | Application URL for email links | Yes |
| `FROM_EMAIL` | Sender email address | No |
| `SECRET_KEY` | Flask secret key | No |

## Project Structure

```
daily-digest/
├── docker-compose.yml
├── .env.example
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── models.py
│   │   ├── routes/
│   │   │   └── subscriptions.py
│   │   ├── services/
│   │   │   ├── digest.py
│   │   │   └── email.py
│   │   └── worker/
│   │       └── scheduler.py
│   └── migrations/
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx
│       ├── components/
│       │   └── SubscribeForm.jsx
│       └── pages/
│           ├── Home.jsx
│           └── Unsubscribe.jsx
└── nginx/
    └── nginx.conf
```

## License

MIT
