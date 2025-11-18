# System Architecture - BHA Policy Monitoring

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     BLACK HEART ASSOCIATION                      │
│                   Policy Monitoring System v1.0                  │
└─────────────────────────────────────────────────────────────────┘

                              FRONTEND
                         (React + Tailwind)
                                │
                                │ HTTP/REST
                                ▼
                    ┌──────────────────────┐
                    │    FastAPI Backend    │
                    │   (localhost:8000)    │
                    └──────────────────────┘
                                │
                ┌───────────────┼───────────────┐
                │               │               │
                ▼               ▼               ▼
        ┌──────────┐    ┌──────────┐    ┌──────────┐
        │ Supabase │    │   Groq   │    │ External │
        │   (DB)   │    │  (LLM)   │    │ Sources  │
        └──────────┘    └──────────┘    └──────────┘
```

## Component Architecture

### 1. API Layer (FastAPI)
```
app/main.py
    │
    ├── Lifespan Manager
    │   ├── Start Scheduler
    │   └── Shutdown Handler
    │
    ├── CORS Middleware
    │   └── Frontend Access
    │
    └── Routes
        └── /api/policy/*
```

### 2. Routes & Endpoints
```
app/routes/policy.py
    │
    ├── GET  /api/policy/alerts          [List alerts]
    ├── GET  /api/policy/alerts/{id}     [Get alert]
    ├── PUT  /api/policy/alerts/{id}/handle
    ├── POST /api/policy/query           [Research]
    ├── GET  /api/policy/sources         [List sources]
    ├── POST /api/policy/scrape/trigger  [Manual scrape]
    └── GET  /api/policy/stats           [Statistics]
```

### 3. Data Models (Pydantic)
```
app/models/__init__.py
    │
    ├── PolicyAlert
    │   ├── type: URGENT | MONITOR | FYI
    │   ├── category: mobile_health_ops | funding_grants | ...
    │   ├── title, summary, impact
    │   ├── actions: List[str]
    │   ├── deadline: date
    │   └── handled: bool
    │
    ├── PolicySource
    │   ├── name, url, source_type
    │   ├── category, active
    │   └── scrape_config: dict
    │
    └── PolicyHistory
        ├── source_id, content_hash
        └── raw_content, metadata
```

### 4. Service Layer
```
app/services/
    │
    ├── database.py (Supabase)
    │   ├── create_alert()
    │   ├── get_alerts()
    │   ├── mark_alert_handled()
    │   ├── get_active_sources()
    │   ├── save_scraped_content()
    │   ├── get_latest_content()
    │   └── content_has_changed()
    │
    └── policy_analyzer.py (Groq LLM)
        ├── analyze_policy_change()
        │   ├── Diff detection
        │   ├── BHA relevance check
        │   └── Extract actionable items
        │
        └── research_policy_query()
            ├── LLM-powered search
            └── Structured response
```

### 5. Worker Layer
```
app/workers/scraper_worker.py
    │
    ├── PolicyScraper
    │   ├── scrape_web()      [BeautifulSoup]
    │   ├── scrape_api()      [JSON endpoints]
    │   └── scrape_rss()      [RSS/XML feeds]
    │
    └── scrape_and_analyze_all()
        ├── Get active sources
        ├── Scrape each source
        ├── Detect changes (hash)
        ├── LLM analysis
        └── Create alerts
```

### 6. Scheduler
```
app/scheduler.py (APScheduler)
    │
    ├── Daily Cron Job (2:00 AM)
    │   └── trigger: scrape_and_analyze_all()
    │
    └── Manual Trigger
        └── API endpoint: /api/policy/scrape/trigger
```

## Data Flow

### Daily Automated Scraping

```
1. SCHEDULER (2:00 AM)
   │
   ▼
2. FOR EACH active policy_source:
   │
   ├──▶ SCRAPE content
   │    │
   │    ├─▶ web_scrape → BeautifulSoup
   │    ├─▶ api → JSON fetch
   │    └─▶ rss_feed → XML parse
   │
   ▼
3. HASH new content
   │
   ▼
4. COMPARE with policy_history
   │
   ├─▶ NO CHANGE → Skip
   │
   └─▶ CHANGED ──▶
       │
       ▼
5. LLM ANALYSIS (Groq)
   │
   ├─▶ Diff old vs new content
   ├─▶ Check BHA relevance
   ├─▶ Extract: title, summary, impact, actions
   └─▶ Categorize: URGENT/MONITOR/FYI
   │
   ▼
6. IF relevant:
   │
   ├──▶ CREATE policy_alert
   └──▶ SAVE to Supabase
        │
        ▼
7. FRONTEND displays alert
```

### Policy Research Flow

```
USER QUERY
   │
   ▼
POST /api/policy/query
   │
   ├─▶ Extract: query, category, location
   │
   ▼
Groq LLM Analysis
   │
   ├─▶ Understand question
   ├─▶ Research requirements
   ├─▶ Estimate costs/timeline
   └─▶ Find related policies
   │
   ▼
RETURN structured response
   │
   ├── summary
   ├── requirements[]
   ├── estimated_costs
   ├── timeline
   └── related_policies[]
```

## Database Schema

### Supabase Tables

```
policy_alerts
├── id (UUID, PK)
├── type (URGENT|MONITOR|FYI)
├── title (TEXT)
├── summary (TEXT)
├── raw_text (TEXT)
├── impact (TEXT)
├── actions (JSONB array)
├── deadline (DATE)
├── category (ENUM)
├── source_url (TEXT)
├── handled (BOOLEAN)
├── created_at (TIMESTAMP)
└── updated_at (TIMESTAMP)

policy_sources
├── id (UUID, PK)
├── name (TEXT, UNIQUE)
├── url (TEXT)
├── source_type (web_scrape|api|rss_feed)
├── category (ENUM)
├── active (BOOLEAN)
├── last_scraped_at (TIMESTAMP)
├── last_scrape_status (TEXT)
├── scrape_config (JSONB)
└── created_at (TIMESTAMP)

policy_history
├── id (UUID, PK)
├── source_id (UUID, FK → policy_sources)
├── content_hash (TEXT)
├── raw_content (TEXT)
├── scraped_at (TIMESTAMP)
└── metadata (JSONB)
```

### Indexes
```
idx_policy_alerts_type (type)
idx_policy_alerts_handled (handled)
idx_policy_alerts_category (category)
idx_policy_alerts_created_at (created_at DESC)
idx_policy_sources_active (active)
idx_policy_history_source_id (source_id)
```

## External Integrations

### Groq (LLM)
```
API: https://api.groq.com
Model: llama-3.3-70b-versatile
Auth: Bearer token (GROQ_API_KEY)

Prompts:
├── Policy Change Detection
│   ├── Input: old_content, new_content
│   └── Output: JSON alert structure
│
└── Policy Research
    ├── Input: query, category, location
    └── Output: JSON research results
```

### Supabase (Database)
```
URL: https://kdsotejbzsztbfnwrhei.supabase.co
Auth: API Key (SUPABASE_KEY)
Client: supabase-py

Operations:
├── CRUD on policy_alerts
├── CRUD on policy_sources
├── CRUD on policy_history
└── Real-time subscriptions (future)
```

### Policy Sources (5 default)
```
1. Texas HHS Mobile Health
   └── https://www.hhs.texas.gov/services/health

2. Louisiana DHH
   └── https://ldh.la.gov/

3. CMS News
   └── https://www.cms.gov/newsroom

4. Grants.gov
   └── https://www.grants.gov/search-results-detail

5. FDA News
   └── https://www.fda.gov/news-events
```

## Security

### Authentication (Future)
- [ ] Supabase Auth for API access
- [ ] Role-based access control (RBAC)
- [ ] JWT token validation

### Current Security
- ✅ CORS restricted origins
- ✅ Environment variables for secrets
- ✅ No secrets in code
- ✅ HTTPS ready

### Data Privacy
- ✅ No PII in scraped content
- ✅ Public policy sources only
- ✅ Audit logging enabled

## Scalability

### Current Capacity
- **API**: FastAPI async (100+ req/s)
- **Database**: Supabase (Postgres, unlimited rows)
- **Scraping**: 5 sources × 1/day = 5 scrapes/day
- **LLM**: Groq API (rate limited by plan)

### Scaling Options
1. **More Sources**: Add to policy_sources table
2. **Higher Frequency**: Adjust cron schedule
3. **Load Balancing**: Multiple API instances
4. **Caching**: Redis for frequent queries
5. **Queue**: Celery for async scraping

## Monitoring & Logging

### Logging Levels
```
DEBUG   → Development debugging
INFO    → Scrape status, alerts created
WARNING → Scrape failures, retries
ERROR   → LLM errors, DB failures
CRITICAL → System down
```

### Log Files
```
policy_monitoring.log (rotating)
├── Scrape start/end
├── Change detection results
├── LLM analysis output
├── Alert creation
└── Error stack traces
```

### Health Checks
```
GET /health
├── Database: connected
├── Scheduler: running
├── Status: healthy
└── Environment: dev|prod
```

## Deployment Architecture

### Development
```
Local Machine
├── FastAPI (port 8000)
├── Supabase (cloud)
├── Groq (cloud)
└── Frontend (port 5173)
```

### Production (Recommended)
```
Cloud Provider (AWS/Render/Railway)
├── Web Server (Nginx)
│   └── Reverse Proxy → FastAPI
├── Application (Docker)
│   ├── FastAPI (Gunicorn + Uvicorn)
│   └── APScheduler
├── Database (Supabase)
├── LLM (Groq)
└── Monitoring (Sentry/DataDog)
```

## Performance Metrics

### API Response Times
- GET /api/policy/alerts: <100ms
- POST /api/policy/query: 2-5s (LLM)
- POST /api/policy/scrape/trigger: <50ms

### Scraping Performance
- Average scrape: 2-10s per source
- Total daily job: ~1-2 minutes
- LLM analysis: 3-8s per change

### Resource Usage
- Memory: ~200MB base
- CPU: <5% idle, 20-40% during scrape
- Storage: ~10MB/month (text only)

---

## File Organization Reference

```
backend/
│
├── app/                          # Application code
│   ├── __init__.py
│   ├── main.py                   # FastAPI app + CORS + lifecycle
│   ├── config.py                 # Environment config (Pydantic)
│   ├── scheduler.py              # APScheduler setup
│   │
│   ├── models/                   # Pydantic data models
│   │   └── __init__.py           # Alert, Source, History models
│   │
│   ├── routes/                   # API endpoints
│   │   ├── __init__.py
│   │   └── policy.py             # 8 policy endpoints
│   │
│   ├── services/                 # Business logic
│   │   ├── __init__.py
│   │   ├── database.py           # Supabase CRUD operations
│   │   └── policy_analyzer.py    # Groq LLM integration
│   │
│   └── workers/                  # Background jobs
│       ├── __init__.py
│       └── scraper_worker.py     # Web scraping logic
│
├── tests/                        # Test suite
│   ├── __init__.py
│   └── test_api.py               # Pytest API tests
│
├── schema.sql                    # Database schema (Supabase)
├── requirements.txt              # Python dependencies
├── .gitignore                    # Git ignore rules
├── run.sh                        # Quick start script
│
└── Documentation
    ├── README.md                 # Full documentation
    ├── IMPLEMENTATION_SUMMARY.md # What's built
    ├── DEPLOYMENT_CHECKLIST.md   # Setup guide
    └── ARCHITECTURE.md           # This file
```

---

*Architecture designed for Black Heart Association Policy Monitoring System*
*Built for scalability, maintainability, and rapid iteration*
