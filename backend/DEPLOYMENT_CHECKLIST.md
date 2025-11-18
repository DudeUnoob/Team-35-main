# 🚀 BHA Policy Monitoring - Deployment Checklist

## Pre-Deployment Setup

### 1. Database Setup ✅
- [ ] Open Supabase dashboard: https://supabase.com/dashboard
- [ ] Navigate to SQL Editor
- [ ] Copy & run `backend/schema.sql`
- [ ] Verify tables created:
  - [ ] `policy_alerts`
  - [ ] `policy_sources`
  - [ ] `policy_history`
- [ ] Check 5 default sources inserted in `policy_sources`

### 2. Environment Configuration ✅
- [x] Supabase URL set in `.env`
- [x] Supabase Key set in `.env`
- [x] Groq API Key set in `.env`
- [ ] Verify Groq key is active: https://console.groq.com

### 3. Python Environment
- [ ] Python 3.11+ installed
- [ ] Run: `cd backend`
- [ ] Run: `python3 -m venv venv`
- [ ] Run: `source venv/bin/activate`
- [ ] Run: `pip install -r requirements.txt`

---

## Testing Locally

### 4. Start the Server
```bash
cd backend
./run.sh
# OR
python -m app.main
```

Expected output:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

### 5. Verify Endpoints
- [ ] Open: http://localhost:8000
  - Should show: `{"status": "online", ...}`
- [ ] Open: http://localhost:8000/docs
  - Should show: Interactive API documentation
- [ ] Open: http://localhost:8000/health
  - Should show: `{"status": "healthy", ...}`

### 6. Test API Calls

**Get Alerts:**
```bash
curl http://localhost:8000/api/policy/alerts
# Should return: [] (empty array initially)
```

**Get Sources:**
```bash
curl http://localhost:8000/api/policy/sources
# Should return: array of 5 policy sources
```

**Policy Research:**
```bash
curl -X POST http://localhost:8000/api/policy/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What are Texas mobile health unit requirements?", "location": "Texas"}'
# Should return: JSON with summary, requirements, etc.
```

**Trigger Manual Scrape:**
```bash
curl -X POST http://localhost:8000/api/policy/scrape/trigger
# Should return: {"status": "success", "message": "Policy scraping job triggered"}
```

### 7. Run Tests
```bash
cd backend
pytest tests/ -v

# Expected: All tests pass
# Should show: 8 passed
```

---

## Functional Testing

### 8. Test Scraping Pipeline
- [ ] Trigger manual scrape: `POST /api/policy/scrape/trigger`
- [ ] Wait 30-60 seconds
- [ ] Check logs: `tail -f backend/policy_monitoring.log`
- [ ] Verify scrape status in `policy_sources` table (Supabase)
- [ ] Check if any alerts created: `GET /api/policy/alerts`

### 9. Test Alert Creation
If no alerts auto-created, manually insert test alert in Supabase:
```sql
INSERT INTO policy_alerts (type, title, summary, category, impact, actions)
VALUES (
  'URGENT',
  'Test Alert - TX Permit Update',
  'This is a test alert for verification',
  'mobile_health_ops',
  'Test impact on operations',
  '["Review requirements", "Schedule meeting", "Update documentation"]'::jsonb
);
```

Then verify:
- [ ] `GET /api/policy/alerts` returns the alert
- [ ] `PUT /api/policy/alerts/{id}/handle` marks it handled
- [ ] `GET /api/policy/stats` shows correct counts

### 10. Verify Scheduler
- [ ] Check scheduler is running (in logs)
- [ ] Confirm cron job scheduled for 2:00 AM
- [ ] Or uncomment interval trigger in `scheduler.py` for testing

---

## Frontend Integration

### 11. CORS Configuration
- [ ] Verify CORS origins in `app/main.py` include your frontend URL
- [ ] Default includes: `http://localhost:3000`, `http://localhost:5173`
- [ ] Add production URL when deployed

### 12. API Integration Points
Frontend should call:
- `GET /api/policy/alerts?handled=false` - Unhandled alerts for dashboard
- `GET /api/policy/stats` - Statistics for overview
- `POST /api/policy/query` - Policy research tool
- `PUT /api/policy/alerts/{id}/handle` - Mark alerts handled

---

## Production Deployment

### 13. Security Hardening
- [ ] Change `LOG_LEVEL=WARNING` in production
- [ ] Use environment-specific `.env` files
- [ ] Never commit API keys to git
- [ ] Enable HTTPS only
- [ ] Add rate limiting (optional)

### 14. Deployment Options

**Option A: Traditional Server (EC2, etc.)**
```bash
# Install dependencies
pip install -r requirements.txt

# Run with production settings
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

# Or use gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

**Option B: Docker**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app ./app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t bha-policy-backend .
docker run -p 8000:8000 --env-file .env bha-policy-backend
```

**Option C: Serverless (Railway, Render, etc.)**
- Point to `app/main.py`
- Set environment variables in dashboard
- Auto-deploys on git push

### 15. Monitoring & Logging
- [ ] Set up error tracking (Sentry, Rollbar)
- [ ] Configure log aggregation (CloudWatch, LogDNA)
- [ ] Set up uptime monitoring
- [ ] Create alerts for failed scrapes

---

## Hackathon Demo Prep

### 16. Demo Checklist
- [ ] Backend running locally or deployed
- [ ] Sample alerts in database
- [ ] Policy research endpoint tested
- [ ] Frontend connected (if ready)
- [ ] Logs show successful scrapes
- [ ] API docs accessible at `/docs`

### 17. Demo Flow
1. **Show Dashboard** - Display active alerts
2. **Explain Automation** - Daily scraping at 2 AM
3. **Trigger Manual Scrape** - Live demo of scraping
4. **Show LLM Analysis** - How alerts are created
5. **Policy Research** - Ask natural language question
6. **Mark Handled** - Staff workflow demo

### 18. Backup Plans
- [ ] Have screenshots of working system
- [ ] Prepare video recording if live demo fails
- [ ] Have sample API responses ready
- [ ] Test on multiple networks/devices

---

## Troubleshooting

### Common Issues

**"Module not found" errors**
```bash
cd backend
pip install -r requirements.txt
export PYTHONPATH="${PYTHONPATH}:/Users/dam_kamani/Downloads/Team-35/backend"
```

**Database connection fails**
- Check Supabase project is active
- Verify credentials in `.env`
- Ensure tables exist (run schema.sql)

**Scraping returns no results**
- Check source URLs are accessible
- Review `scrape_config` in `policy_sources` table
- Inspect logs for errors

**LLM analysis fails**
- Verify Groq API key
- Check API quota at https://console.groq.com
- Test with simpler content

**Scheduler not running**
- Check startup logs for scheduler messages
- Verify APScheduler is installed
- Look for "scheduler started" in logs

---

## Post-Deployment

### 19. Monitoring
- [ ] Check daily scrape runs successfully
- [ ] Review alert creation patterns
- [ ] Monitor API response times
- [ ] Track error rates

### 20. Iteration
- [ ] Gather staff feedback on alerts
- [ ] Tune LLM prompts for better accuracy
- [ ] Add new policy sources as needed
- [ ] Adjust scrape frequency if needed

---

## Success Criteria ✅

**Minimum Viable**:
- [x] Backend API running
- [x] Database tables created
- [x] Scraping pipeline functional
- [x] LLM analysis working
- [x] API endpoints accessible

**Demo Ready**:
- [ ] Sample alerts in system
- [ ] Manual scrape tested
- [ ] Policy research working
- [ ] Frontend connected (optional)
- [ ] Logs clean and informative

**Production Ready**:
- [ ] Deployed to server
- [ ] HTTPS enabled
- [ ] Monitoring configured
- [ ] Error tracking active
- [ ] Documentation complete

---

## Quick Reference

**Start Server**: `./backend/run.sh`
**Run Tests**: `pytest backend/tests/ -v`
**View Logs**: `tail -f backend/policy_monitoring.log`
**API Docs**: http://localhost:8000/docs
**Trigger Scrape**: `curl -X POST http://localhost:8000/api/policy/scrape/trigger`

**Key Files**:
- Main app: `backend/app/main.py`
- Routes: `backend/app/routes/policy.py`
- Scraper: `backend/app/workers/scraper_worker.py`
- LLM: `backend/app/services/policy_analyzer.py`
- DB: `backend/schema.sql`

---

*Last Updated: Module 2.A Implementation Complete*
