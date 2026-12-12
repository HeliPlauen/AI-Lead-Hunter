# AI Lead Hunter

An autonomous B2B lead generation and qualification microservice built for **AI Automation Agencies**. The system automatically monitors remote job boards for companies struggling with manual operational bottlenecks, qualifies them using **Google Gemini AI**, generates tailored B2B outreach pitches, and dispatches hot leads to external workflows (e.g., **n8n** or CRM) via webhooks.

## Architecture & Tech Stack

* **Backend & API:** Python 3.12, Django 5, Django REST Framework (DRF)
* **AI Engine:** Google Gemini (`gemini-3.5-flash-lite`) with Pydantic **Structured Outputs**
* **Task Queue & Scheduling:** Celery + Redis (`celery_worker` for async processing, `celery_beat` for autonomous periodic runs every 30 minutes)
* **Database:** PostgreSQL 16 (with deduplication via unique external job IDs)
* **Automation / Integration:** Ready-to-use Webhook dispatcher + self-hosted **n8n** instance
* **Infrastructure:** Docker & Docker Compose

## How It Works

1. **Automated Ingestion:** `celery_beat` triggers the `run_lead_hunting_pipeline` task on a schedule (or manually via REST API).
2. **Pre-filtering & Deduplication:** Fetches fresh listings from the Remotive Public API, filters by operational/automation keywords, and skips records already stored in PostgreSQL to save LLM tokens.
3. **AI Qualification:** Sends clean job descriptions to Gemini AI, which returns a strictly typed JSON object containing:
   * `score` (1–10 fit score for AI automation services)
   * `pain_point` (identified manual bottleneck)
   * `automation_idea` (concrete AI agent or n8n/Python workflow solution)
   * `cold_pitch` (personalized, non-spammy outreach message)
4. **Routing & Webhooks:** Leads scoring `>= 7` are marked as `Qualified (Hot)` and automatically pushed via HTTP `POST` to `N8N_WEBHOOK_URL` if configured.

## Quick Start (Docker)

> **Note for Windows Users (WSL2):** Run all commands inside your WSL2 (Ubuntu) terminal. If your repository is located on a Windows drive, navigate to it via `/mnt/c/path/to/AI-Lead-Hunter` (or clone directly into your native WSL home directory `~/projects/` for faster Docker I/O performance).

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd AI-Lead-Hunter
```

### 2. Configure Environment Variables
Create a `.env` file in the project root (you can copy from `.env.example` if present):

```env
DEBUG=1
SECRET_KEY=your-secret-key
POSTGRES_DB=leads_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres_password
POSTGRES_HOST=db
POSTGRES_PORT=5432
REDIS_URL=redis://redis:6379/0

GEMINI_API_KEY=your_google_ai_studio_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
N8N_WEBHOOK_URL=
```

### 3. Build and Start All Containers
```bash
docker compose up --build -d
```

Verify that all services (`db`, `redis`, `web`, `celery_worker`, `celery_beat`, `n8n`) are running:
```bash
docker compose ps
```

### 4. Initialize Database & Create Superuser
```bash
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

### 5. Trigger a Test Run (Optional)
Instead of waiting 30 minutes for the `celery_beat` schedule, you can trigger the pipeline immediately via CLI or REST API:
```bash
docker compose exec web python manage.py shell -c "from leads.tasks import run_lead_hunting_pipeline; run_lead_hunting_pipeline.delay(5)"
```

Monitor worker execution logs:
```bash
docker compose logs -f celery_worker
```

## Endpoints & Interfaces

* **Django Admin Panel:** `http://localhost:8000/admin/` — inspect leads, filter by AI score/status, and review generated pitches.
* **List Leads (REST API):** `GET http://localhost:8000/api/leads/` (supports `?status=qualified` and `?min_score=7` query filters).
* **Trigger Hunt Manually:** `POST http://localhost:8000/api/leads/hunt/` (body: `{"limit": 5}`).
* **n8n Workflow Engine:** `http://localhost:5678/` — local self-hosted instance ready to receive lead webhooks.
