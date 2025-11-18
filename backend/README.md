# BHA Policy Monitoring Backend

Backend API for Black Heart Association's Policy Intelligence System - Module 2.A

## Overview

Automated policy monitoring system that:
- **Scrapes** policy sources daily (Texas HHS, Louisiana DHH, CMS, Grants.gov, FDA)
- **Detects** changes using content hashing and diff analysis
- **Analyzes** relevance to BHA operations using Groq LLM
- **Alerts** staff with actionable intelligence (URGENT/MONITOR/FYI)
- **Enables** policy research via LLM-powered queries

## Architecture

```
backend/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration management
│   ├── scheduler.py         # APScheduler cron jobs
│   ├── models/              # Pydantic data models
│   ├── routes/              # API endpoints
│   │   └── policy.py        # Policy monitoring routes
│   ├── services/            # Business logic
│   │   ├── database.py      # Supabase operations
│   │   └── policy_analyzer.py  # Groq LLM integration
│   └── workers/
│       └── scraper_worker.py   # Web scraping logic
├── tests/                   # Pytest test suite
├── requirements.txt         # Python dependencies
└── schema.sql              # Supabase database schema
```

## Setup Instructions

### 1. Database Setup (Supabase)

Run the SQL schema to create tables:

```sql
-- Go to Supabase SQL Editor and run:
-- /Users/dam_kamani/Downloads/Team-35/backend/schema.sql
```

This creates:
- `policy_alerts` - Processed policy alerts
- `policy_sources` - Monitored sources & scrape config
- `policy_history` - Raw scraped content for change detection

### 2. Environment Variables

The `.env` file should already contain:

```env
SUPABASE_URL=https://kdsotejbzsztbfnwrhei.supabase.co
SUPABASE_KEY=eyJhbGci...
GROQ_API_KEY=gsk_...
SCRAPE_INTERVAL_HOURS=24
LOG_LEVEL=INFO
```

### 3. Install Dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Run the Application

```bash
# Development mode with auto-reload
python -m app.main

# Or using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **Health**: http://localhost:8000/health

## API Endpoints

### Policy Alerts

- `GET /api/policy/alerts` - Get all alerts (with filters)
  - Query params: `type`, `handled`, `category`, `limit`
- `GET /api/policy/alerts/{id}` - Get specific alert
- `PUT /api/policy/alerts/{id}/handle` - Mark alert as handled

### Policy Research

- `POST /api/policy/query` - LLM-powered policy research
  ```json
  {
    "query": "Louisiana mobile health permit requirements 2026",
    "location": "Louisiana",
    "category": "mobile_health_ops"
  }
  ```

### Sources & Monitoring

- `GET /api/policy/sources` - List monitored sources
- `POST /api/policy/scrape/trigger` - Manually trigger scrape
- `GET /api/policy/stats` - Get monitoring statistics

## Automated Scraping

The scheduler runs daily at **2:00 AM** and:

1. Scrapes all active policy sources
2. Compares with previous content (hash-based change detection)
3. Analyzes changes with Groq LLM
4. Creates alerts for BHA-relevant changes
5. Categorizes by urgency (URGENT/MONITOR/FYI)

### Manual Trigger

```bash
curl -X POST http://localhost:8000/api/policy/scrape/trigger
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_api.py::test_policy_query_endpoint -v

# With coverage
pytest tests/ --cov=app
```

## Logging

Logs are written to:
- **Console** - stdout (development)
- **File** - `policy_monitoring.log`

Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

## Policy Categories

1. **mobile_health_ops** - Permits, inspections, HIPAA, vehicle requirements
2. **funding_grants** - Grant opportunities, DEI requirements, sponsor rules
3. **screening_regulations** - Test types, reporting, referral protocols
4. **expansion_planning** - New state requirements (Louisiana 2026 focus)

## Alert Types

- **URGENT** 🔴 - Immediate action required (permits, deadlines, compliance)
- **MONITOR** 🟡 - Watch for developments (pending proposals, comment periods)
- **FYI** 🟢 - Informational (new grants, positive updates)

## Example Workflow

1. **Daily scraping** detects Texas HHS updated mobile health permit requirements
2. **LLM analyzes** the change and identifies it affects BHA's Cardi V vehicle
3. **System creates** URGENT alert:
   ```json
   {
     "type": "URGENT",
     "title": "TX Mobile Health Unit Annual Inspection Required",
     "summary": "Texas now requires annual inspections for mobile health units",
     "impact": "Cardi V vehicle must be inspected by Dec 31, 2025",
     "actions": [
       "Schedule inspection with TX health dept",
       "Budget $500 for inspection fee",
       "Update insurance documentation"
     ],
     "deadline": "2025-12-31"
   }
   ```
4. **Dashboard displays** alert to staff
5. **Staff reviews** and marks as handled

## Troubleshooting

### Database Connection Issues
- Verify Supabase credentials in `.env`
- Check Supabase project is active
- Ensure tables are created (run `schema.sql`)

### Scraping Failures
- Check source URLs are accessible
- Review `policy_sources` table for error messages
- Inspect logs: `tail -f policy_monitoring.log`

### LLM Analysis Issues
- Verify Groq API key is valid
- Check API quota/rate limits
- Review model availability (llama-3.3-70b-versatile)

## Development Notes

### Adding New Policy Sources

Add to `policy_sources` table:

```sql
INSERT INTO policy_sources (name, url, source_type, category, scrape_config)
VALUES (
  'New Source',
  'https://example.com',
  'web_scrape',
  'mobile_health_ops',
  '{"selectors": [".content", ".news"]}'::jsonb
);
```

### Customizing Scrape Schedule

Edit [app/scheduler.py](app/scheduler.py):

```python
# Change from 2 AM to different time
scheduler.add_job(
    scrape_and_analyze_all,
    trigger=CronTrigger(hour=10, minute=30),  # 10:30 AM
    ...
)
```

## Deployment

### Production Considerations

1. **Environment**: Set `LOG_LEVEL=WARNING` in production
2. **CORS**: Add production frontend URLs to `app/main.py`
3. **Secrets**: Use secure secret management (AWS Secrets Manager, etc.)
4. **Scaling**: Consider rate limiting for API endpoints
5. **Monitoring**: Add application monitoring (Sentry, DataDog)

### Docker Deployment (Optional)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app ./app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## License

Black Heart Association - Internal Hackathon Project
