# 🚀 Quick Start Guide - BHA Policy Monitoring

## 30-Second Setup

```bash
# 1. Setup database (copy schema.sql to Supabase SQL Editor and run)

# 2. Start backend
cd backend
./run.sh

# 3. Open browser
open http://localhost:8000/docs
```

That's it! 🎉

---

## Essential Commands

```bash
# Start server
./run.sh
# OR
python -m app.main

# Run tests
pytest tests/ -v

# View logs
tail -f policy_monitoring.log

# Manual scrape
curl -X POST http://localhost:8000/api/policy/scrape/trigger
```

---

## Key URLs

- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **Health**: http://localhost:8000/health
- **Supabase**: https://supabase.com/dashboard

---

## API Endpoints (Quick Reference)

```bash
# Get all alerts
GET /api/policy/alerts

# Get urgent unhandled alerts
GET /api/policy/alerts?type=URGENT&handled=false

# Mark alert handled
PUT /api/policy/alerts/{id}/handle

# Policy research
POST /api/policy/query
{
  "query": "Louisiana mobile health requirements 2026",
  "location": "Louisiana"
}

# Get sources
GET /api/policy/sources

# Get stats
GET /api/policy/stats

# Trigger scrape
POST /api/policy/scrape/trigger
```

---

## cURL Examples

**Get Alerts:**
```bash
curl http://localhost:8000/api/policy/alerts
```

**Policy Research:**
```bash
curl -X POST http://localhost:8000/api/policy/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are Texas mobile health unit requirements?",
    "location": "Texas",
    "category": "mobile_health_ops"
  }'
```

**Trigger Scrape:**
```bash
curl -X POST http://localhost:8000/api/policy/scrape/trigger
```

**Get Stats:**
```bash
curl http://localhost:8000/api/policy/stats | jq
```

---

## Environment Variables (.env)

```env
# Already configured ✅
SUPABASE_URL=https://kdsotejbzsztbfnwrhei.supabase.co
SUPABASE_KEY=eyJhbGci...
GROQ_API_KEY=gsk_...

# Optional tweaks
SCRAPE_INTERVAL_HOURS=24  # Change scrape frequency
LOG_LEVEL=INFO            # DEBUG, INFO, WARNING, ERROR
```

---

## Database Schema (Run Once)

Copy `backend/schema.sql` to Supabase SQL Editor and execute.

Creates 3 tables:
- `policy_alerts` - Alerts for staff
- `policy_sources` - Monitored sources (5 pre-configured)
- `policy_history` - Scraped content for change detection

---

## Project Structure

```
backend/
├── app/
│   ├── main.py              # Start here
│   ├── routes/policy.py     # API endpoints
│   ├── services/
│   │   ├── database.py      # Supabase
│   │   └── policy_analyzer.py # Groq LLM
│   └── workers/
│       └── scraper_worker.py # Web scraping
├── tests/test_api.py        # Tests
└── schema.sql               # Database setup
```

---

## Common Tasks

### Add New Policy Source
```sql
-- Run in Supabase SQL Editor
INSERT INTO policy_sources (name, url, source_type, category, scrape_config)
VALUES (
  'Georgia DHR',
  'https://dph.georgia.gov/',
  'web_scrape',
  'expansion_planning',
  '{"selectors": [".news", ".alerts"]}'::jsonb
);
```

### Test Alert Creation
```sql
-- Run in Supabase SQL Editor
INSERT INTO policy_alerts (type, title, summary, category, actions)
VALUES (
  'URGENT',
  'Test Alert',
  'This is a test alert',
  'mobile_health_ops',
  '["Action 1", "Action 2"]'::jsonb
);
```

### Change Scrape Schedule
Edit `backend/app/scheduler.py`:
```python
# Line 17: Change from 2 AM to different time
trigger=CronTrigger(hour=10, minute=0),  # 10 AM
```

---

## Troubleshooting

**Server won't start:**
```bash
# Check Python version (need 3.11+)
python --version

# Reinstall dependencies
pip install -r requirements.txt

# Check .env file exists
cat ../.env
```

**Database errors:**
```bash
# Verify Supabase connection
curl http://localhost:8000/health

# Check tables exist in Supabase dashboard
# Ensure schema.sql was run
```

**Scraping fails:**
```bash
# Check logs
tail -f policy_monitoring.log

# Test source URLs manually
curl https://www.hhs.texas.gov/services/health
```

**No alerts created:**
```bash
# Scrape manually
curl -X POST http://localhost:8000/api/policy/scrape/trigger

# Check policy_history table for scraped content
# Verify sources are active in policy_sources
```

---

## Testing Flow

1. **Start server**: `./run.sh`
2. **Verify health**: `curl http://localhost:8000/health`
3. **Check sources**: `curl http://localhost:8000/api/policy/sources`
4. **Trigger scrape**: `curl -X POST http://localhost:8000/api/policy/scrape/trigger`
5. **Wait 30-60s**
6. **Check alerts**: `curl http://localhost:8000/api/policy/alerts`
7. **View logs**: `tail policy_monitoring.log`

---

## Dependencies

```txt
fastapi==0.115.0          # Web framework
uvicorn==0.32.0           # ASGI server
supabase==2.9.1           # Database client
groq==0.11.0              # LLM API
beautifulsoup4==4.12.3    # Web scraping
apscheduler==3.10.4       # Cron jobs
pytest==8.3.3             # Testing
```

---

## What Runs Automatically

✅ **Daily at 2:00 AM**:
- Scrape all active policy sources
- Detect content changes
- Analyze with LLM (Groq)
- Create alerts if BHA-relevant
- Update database

✅ **On Every API Request**:
- CORS validation
- Request logging
- Response formatting

✅ **On Startup**:
- Load environment config
- Connect to Supabase
- Start scheduler
- Initialize Groq client

---

## Demo Checklist

- [ ] Backend running (`./run.sh`)
- [ ] Health check passing
- [ ] At least 1 alert in database
- [ ] Policy research tested
- [ ] API docs accessible at `/docs`
- [ ] Logs showing activity

---

## Next Steps

1. **Frontend Integration**: Connect React dashboard to API
2. **Add Sources**: Insert more policy sources in Supabase
3. **Tune LLM**: Refine prompts for better accuracy
4. **Deploy**: Push to Railway/Render/EC2

---

## Documentation Index

- 📖 [README.md](README.md) - Full documentation
- 🏗️ [ARCHITECTURE.md](ARCHITECTURE.md) - System design
- 📋 [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - What's built
- ✅ [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md) - Setup steps
- ⚡ [QUICK_START.md](QUICK_START.md) - This file

---

## Support

- **Logs**: `tail -f policy_monitoring.log`
- **API Docs**: http://localhost:8000/docs
- **Supabase Dashboard**: https://supabase.com/dashboard
- **Groq Console**: https://console.groq.com

---

*Built for Black Heart Association Hackathon - Module 2.A: Policy Monitoring Engine*
