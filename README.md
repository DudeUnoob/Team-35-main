# Team-35
# Black Heart Association Health Dashboard

A comprehensive healthcare analytics dashboard for tracking mobile cardiovascular health screening events, monitoring health outcomes, and staying informed about policy changes affecting healthcare operations.

## 🎯 Overview

The BHA (Black Heart Association) Health Dashboard provides real-time insights into cardiovascular health screening programs, enabling healthcare organizations to:

- Track screening events and health outcomes across communities
- Monitor demographic data and underserved populations
- Analyze ML-powered insights for targeted interventions
- Receive real-time policy alerts affecting healthcare operations
- Visualize data through interactive maps and charts

## ✨ Features

### 📊 Dashboard & Analytics
- **Real-time Metrics**: Track total screenings, high-risk individuals found, follow-up rates, and communities served
- **Interactive Charts**: Visualize trends over time with responsive charts powered by Recharts
- **Date Range Filtering**: Analyze data for specific time periods

### 🗺️ Geographic Insights
- **Heat Maps**: Visualize screening coverage across regions using Mapbox GL
- **Target Area Management**: Plan and track coverage in priority areas

### 👥 Demographics & Health Outcomes
- **Age Distribution**: Track screenings across age groups (0-17, 18-25, 26-34, 35-44, 45-54, 55-64, 65+)
- **Gender Analytics**: Monitor male/female participation rates
- **Insurance Coverage**: Analyze distribution of Medicaid, Medicare, private insurance, and uninsured
- **Risk Indicators**: Track high cholesterol, high blood pressure, high A1C, and high Lp(a) findings

### 🤖 ML-Powered Insights
- **Predictive Analytics**: AI-generated recommendations for targeting underserved areas
- **Model Performance**: Track accuracy, precision, recall, and F1 scores
- **Training Status**: Monitor ML model training progress
- **Actionable Recommendations**: Get data-driven suggestions for community outreach

### 🔔 Policy Notifications
- **Alert Prioritization**: URGENT, MONITOR, and FYI severity levels
- **Category Filtering**: Organize alerts by funding, regulations, screening protocols, and expansion planning
- **Action Tracking**: Mark alerts as handled and track recommended actions

### 📅 Event Management
- **Past Events Tracking**: View historical screening events with detailed metrics
- **Location Data**: Track events by city, state, and ZIP code
- **Health Metrics**: Monitor findings per event (high cholesterol, BP, A1C, Lp(a))
- **Demographic Breakdown**: View age, gender, and insurance distribution per event

## 🛠️ Tech Stack

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **shadcn/ui** - Component library
- **Recharts** - Data visualization
- **Google Maps API** - Interactive maps
- **React Router** - Navigation
- **TanStack Query** - Data fetching and caching
- **date-fns** - Date manipulation
- **Sonner** - Toast notifications
### Backend
- **Supabase** - Backend as a Service
  - PostgreSQL database
  - Row Level Security (RLS)
  - Realtime subscriptions

## 🚀 Getting Started

### Prerequisites
- Node.js 18+ or Bun
- Supabase account (already configured)

### Installation

1. **Clone the repository**
```bash
git clone <YOUR_GIT_URL>
cd heart-reach-dashboard
```

2. **Install dependencies**
```bash
npm install
# or
bun install
```

3. **Environment Configuration**

The project uses the following Supabase configuration:
- Supabase URL: `https://kdsotejbzsztbfnwrhei.supabase.co`
- Supabase Anon Key: (configured in `src/integrations/supabase/client.ts`)

4. **Run the development server**
```bash
npm run dev
# or
bun dev
```

The app will be available at `http://localhost:5173`

## 📁 Project Structure

```
Team-35
├─ IMPLEMENTATION_SUMMARY.md
├─ MODULE_2A_COMPLETE.md
├─ NOTIFICATION_SYSTEM_README.md
├─ QUICK_START.md
├─ README.md
├─ Team-35
│  ├─ Accessing_server.pdf
│  ├─ Team-35.pem
│  ├─ Team-35.ppk
│  └─ Team-35_Server_Details.txt
├─ Team-35-2.pem
├─ Team-35.zip
├─ backend
│  ├─ ARCHITECTURE.md
│  ├─ DEPLOYMENT_CHECKLIST.md
│  ├─ GROQ_INTEGRATION_COMPLETE.md
│  ├─ IMPLEMENTATION_SUMMARY.md
│  ├─ LINK_DISCOVERY_COMPLETE.md
│  ├─ MODULE_2B_IMPLEMENTATION.md
│  ├─ MODULE_2_IMPLEMENTATION_SUMMARY.md
│  ├─ POLICY_SOURCES_STATUS.md
│  ├─ QUICK_START.md
│  ├─ README.md
│  ├─ app
│  │  ├─ __init__.py
│  │  ├─ auth.py
│  │  ├─ config.py
│  │  ├─ main.py
│  │  ├─ ml
│  │  │  ├─ __init__.py
│  │  │  ├─ features.py
│  │  │  └─ predictor.py
│  │  ├─ models
│  │  │  └─ __init__.py
│  │  ├─ routes
│  │  │  ├─ __init__.py
│  │  │  ├─ auth.py
│  │  │  ├─ ml.py
│  │  │  ├─ notifications.py
│  │  │  └─ policy.py
│  │  ├─ scheduler.py
│  │  ├─ services
│  │  │  ├─ __init__.py
│  │  │  ├─ database.py
│  │  │  ├─ link_discovery.py
│  │  │  ├─ notification_manager.py
│  │  │  └─ policy_analyzer.py
│  │  └─ workers
│  │     ├─ __init__.py
│  │     └─ scraper_worker.py
│  ├─ policy_monitoring.log
│  ├─ query_events.py
│  ├─ requirements.txt
│  ├─ run.sh
│  ├─ schema.sql
│  ├─ test_groq_integration.py
│  ├─ test_link_discovery.py
│  ├─ test_ml_endpoints.py
│  ├─ test_notifications.py
│  └─ tests
│     ├─ __init__.py
│     └─ test_api.py
├─ claude.md
├─ frontend
│  ├─ NOTIFICATION_SYSTEM_COMPLETE.md
│  ├─ README.md
│  ├─ bun.lockb
│  ├─ components.json
│  ├─ eslint.config.js
│  ├─ index.html
│  ├─ package-lock.json
│  ├─ package.json
│  ├─ postcss.config.js
│  ├─ public
│  │  ├─ favicon.ico
│  │  ├─ placeholder.svg
│  │  └─ robots.txt
│  ├─ src
│  │  ├─ App.css
│  │  ├─ App.tsx
│  │  ├─ components
│  │  │  ├─ ProtectedRoute.tsx
│  │  │  ├─ dashboard
│  │  │  │  ├─ DateRangeFilter.tsx
│  │  │  │  ├─ MetricCard.tsx
│  │  │  │  ├─ Navigation.tsx
│  │  │  │  ├─ NotificationBell.tsx
│  │  │  │  ├─ PolicyAlertsFilters.tsx
│  │  │  │  └─ PolicyNotifications.tsx
│  │  │  ├─ map
│  │  │  │  └─ PovertyHeatmap.tsx
│  │  │  └─ ui
│  │  │     ├─ accordion.tsx
│  │  │     ├─ alert-dialog.tsx
│  │  │     ├─ alert.tsx
│  │  │     ├─ aspect-ratio.tsx
│  │  │     ├─ avatar.tsx
│  │  │     ├─ badge.tsx
│  │  │     ├─ breadcrumb.tsx
│  │  │     ├─ button.tsx
│  │  │     ├─ calendar.tsx
│  │  │     ├─ card.tsx
│  │  │     ├─ carousel.tsx
│  │  │     ├─ chart.tsx
│  │  │     ├─ checkbox.tsx
│  │  │     ├─ collapsible.tsx
│  │  │     ├─ command.tsx
│  │  │     ├─ context-menu.tsx
│  │  │     ├─ dialog.tsx
│  │  │     ├─ drawer.tsx
│  │  │     ├─ dropdown-menu.tsx
│  │  │     ├─ form.tsx
│  │  │     ├─ hover-card.tsx
│  │  │     ├─ input-otp.tsx
│  │  │     ├─ input.tsx
│  │  │     ├─ label.tsx
│  │  │     ├─ menubar.tsx
│  │  │     ├─ navigation-menu.tsx
│  │  │     ├─ pagination.tsx
│  │  │     ├─ popover.tsx
│  │  │     ├─ progress.tsx
│  │  │     ├─ radio-group.tsx
│  │  │     ├─ resizable.tsx
│  │  │     ├─ scroll-area.tsx
│  │  │     ├─ select.tsx
│  │  │     ├─ separator.tsx
│  │  │     ├─ sheet.tsx
│  │  │     ├─ sidebar.tsx
│  │  │     ├─ skeleton.tsx
│  │  │     ├─ slider.tsx
│  │  │     ├─ sonner.tsx
│  │  │     ├─ switch.tsx
│  │  │     ├─ table.tsx
│  │  │     ├─ tabs.tsx
│  │  │     ├─ textarea.tsx
│  │  │     ├─ toast.tsx
│  │  │     ├─ toaster.tsx
│  │  │     ├─ toggle-group.tsx
│  │  │     ├─ toggle.tsx
│  │  │     ├─ tooltip.tsx
│  │  │     └─ use-toast.ts
│  │  ├─ contexts
│  │  │  ├─ AuthContext.tsx
│  │  │  └─ NotificationContext.tsx
│  │  ├─ data
│  │  │  └─ events_rows.json
│  │  ├─ hooks
│  │  │  ├─ use-mobile.tsx
│  │  │  └─ use-toast.ts
│  │  ├─ index.css
│  │  ├─ lib
│  │  │  ├─ supabase.ts
│  │  │  └─ utils.ts
│  │  ├─ main.tsx
│  │  ├─ pages
│  │  │  ├─ Demographics.tsx
│  │  │  ├─ HealthOutcomes.tsx
│  │  │  ├─ Index.tsx
│  │  │  ├─ Login.tsx
│  │  │  ├─ MLInsights.tsx
│  │  │  ├─ NotFound.tsx
│  │  │  ├─ Notifications.tsx
│  │  │  └─ Overview.tsx
│  │  └─ vite-env.d.ts
│  ├─ tailwind.config.ts
│  ├─ tsconfig.app.json
│  ├─ tsconfig.json
│  ├─ tsconfig.node.json
│  └─ vite.config.ts
├─ index.html
├─ notes
│  ├─ BHA.md
│  └─ BHA_QA.md
├─ script.js
├─ style.css
└─ test_notification_flow.py

```

## 🗄️ Database Schema

### Tables

#### `dashboard_metrics`
Aggregated daily metrics for overview dashboard
- `total_screened` - Total people screened
- `high_risk_found` - High-risk individuals identified
- `follow_up_rate` - Percentage of follow-ups completed
- `communities_served` - Number of communities reached
- `events_hosted` - Number of screening events

#### `events`
Individual screening events with detailed data
- Location data (city, state, ZIP code)
- Demographics (age groups, gender, insurance)
- Health findings (cholesterol, BP, A1C, Lp(a))

#### `policy_alerts`
Policy notifications with actionable insights
- Severity: URGENT, MONITOR, FYI
- Categories: funding, regulations, screening protocols, expansion planning
- Actions, deadlines, and source URLs

#### `policy_sources`
Configured policy news sources
- CDC Media API
- KFF Health News
- Federal Register

### Row Level Security (RLS)
All tables have public read access enabled for dashboard functionality.

## 🔧 Edge Functions

### fetch-health-policy-news
- **Route**: `/functions/v1/fetch-health-policy-news`
- **Purpose**: Fetches health policy updates from external APIs
- **Schedule**: Called every 10 seconds by frontend
- **API Sources**:
  - CDC Media API
  - KFF Health News

### ml-insights
Provides ML-powered analytics:
- `/ml-insights/predictions` - Risk predictions for target areas
- `/ml-insights/recommendations` - AI-generated recommendations
- `/ml-insights/insights` - Detailed insights about underserved areas
- `/ml-insights/model-stats` - Model performance metrics
- `/ml-insights/training-status` - Training status
- `/ml-insights/retrain` - Trigger model retraining

## 🎨 Key Features in Detail

### Real-time Policy Notifications
Uses Supabase Realtime to instantly push new policy alerts:
- WebSocket connection for live updates
- Toast notifications with sound for URGENT alerts
- Persistent read status in localStorage

### ML Insights Integration
Provides data-driven recommendations:
- Risk predictions for specific ZIP codes
- Recommendations for underserved areas
- Model performance tracking (accuracy, precision, recall, F1)
- Actionable next steps based on data patterns

### Interactive Maps
Google Maps API JS visualizations:
- Event locations and coverage density
- Target areas for future screening events

## 📊 Data Export

Export capabilities

- **Chart Images**: Visual representations for presentations

## 🚢 Deployment

### Self-Hosting
Deploy to any static hosting service:
- Vercel
- Netlify
- AWS Amplify
- Cloudflare Pages

Supabase edge functions remain hosted on Supabase infrastructure.

## 🔐 Security

- Row Level Security (RLS) enabled on all tables
- Public read access for dashboard data
- Service role key for edge function operations
- CORS headers configured for cross-origin requests

## 📝 Development

### Local Development
```bash
# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Code Editing
- **Via Lovable**: Visit the project URL and start prompting
- **Local IDE**: Clone repo and push changes (auto-syncs to Lovable)
- **GitHub**: Edit files directly in GitHub web interface
- **Codespaces**: Launch a GitHub Codespace for cloud-based development

## 🤝 Contributing

Contributions are welcome! To contribute:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Push to your fork
5. Open a Pull Request

## 📞 Support

- **Issues**: Open an issue on GitHub

## 🙏 Acknowledgments

- **CDC** for public health data APIs
- **KFF Health News** for policy updates
- **Supabase** for backend infrastructure
- **shadcn/ui** for beautiful UI components
- **Google Maps API** for mapping capabilities

---
