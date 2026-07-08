# 📋 RetroTrack

**Post-Release Retrospective Platform for Release Managers & TPMs**

RetroTrack is a centralized, web-based platform to track post-release incidents, root cause analyses (RCAs), lessons learned, and SLA compliance — integrated with ServiceNow, Jira, and Confluence.

---

## 🚀 Live Demo

> Deploy your own instance using the steps below. A hosted demo is available at:  
> `https://retrotrack.vercel.app` *(replace with your actual URL after deploy)*

---

## 📸 Pages

| Page | Description |
|---|---|
| **Dashboard** | Analytics — MTTR, severity breakdown, release health score, retro log |
| **New Retro** | Intake form — auto-fills from ServiceNow & Jira, SLA matrix, publish to Confluence |
| **Workflow** | Interactive system diagram showing the end-to-end data flow |

---

## 🛠️ Tech Stack

### Frontend
| Tool | Version | Purpose |
|---|---|---|
| React | 18.x | UI framework |
| Vite | 5.x | Build tool & dev server |
| React Router | 6.x | Client-side routing |
| Recharts | 2.x | Dashboard charts |
| Lucide React | 0.383 | Icons |

### Backend
| Tool | Version | Purpose |
|---|---|---|
| Node.js | 20.x LTS | Runtime |
| Express.js | 4.x | REST API |
| Prisma ORM | 5.x | Database access & migrations |
| JSON Web Token | 9.x | Admin authentication |
| Axios | 1.x | External API calls (ServiceNow, Jira, Confluence) |

### Database
| Component | Technology |
|---|---|
| Primary DB | PostgreSQL 15 (Supabase or AWS RDS) |
| ORM | Prisma |
| Migrations | Prisma Migrate |

### DevOps
| Area | Tool |
|---|---|
| Version Control | GitHub |
| CI/CD | GitHub Actions |
| Frontend Hosting | Vercel |
| Backend Hosting | Railway |
| Monitoring | Sentry |

---

## 📁 Repository Structure

```
retrotrack/
├── src/                        # React frontend
│   ├── App.jsx                 # App shell + navigation + auth modal
│   ├── pages/
│   │   ├── Dashboard.jsx       # Analytics dashboard
│   │   ├── IntakeForm.jsx      # Retrospective intake form
│   │   └── WorkflowDiagram.jsx # Interactive workflow diagram
│   ├── components/             # Shared UI primitives
│   │   ├── Section.jsx         # Accordion section wrapper
│   │   ├── TeamPicker.jsx      # Multi-select dropdown
│   │   ├── SLAMatrix.jsx       # SLA matrix panel
│   │   ├── SequenceLog.jsx     # Step-by-step action log
│   │   └── ActionItems.jsx     # Action items list
│   └── data/
│       └── constants.js        # Palette, seed data, SLA matrix, options
├── api/                        # Node.js / Express backend
│   ├── index.js                # Express app entry point
│   ├── routes/
│   │   ├── retros.js           # GET/POST/PUT /api/retros
│   │   ├── fetchSnow.js        # POST /api/fetch-snow
│   │   ├── fetchJira.js        # POST /api/fetch-jira
│   │   ├── publish.js          # POST /api/publish (→ Confluence)
│   │   └── auth.js             # POST /api/auth/login
│   ├── services/
│   │   ├── servicenow.js       # ServiceNow REST API client
│   │   ├── jira.js             # Jira REST API client
│   │   └── confluence.js       # Confluence REST API client
│   └── prisma/
│       ├── schema.prisma       # Database schema
│       └── migrations/         # Auto-generated migration files
├── .github/
│   └── workflows/
│       └── deploy.yml          # GitHub Actions CI/CD pipeline
├── .env.example                # Environment variable template
├── package.json                # Root scripts
├── vite.config.js              # Vite configuration
└── README.md                   # This file
```

---

## ⚙️ Local Development Setup

### Prerequisites

Make sure you have the following installed:

- [Node.js 20.x LTS](https://nodejs.org/)
- [npm 9+](https://www.npmjs.com/)
- [PostgreSQL 15](https://www.postgresql.org/download/) — or a free [Supabase](https://supabase.com) project
- [Git](https://git-scm.com/)

---

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-ORG/retrotrack.git
cd retrotrack
```

---

### 2. Install dependencies

```bash
# Install all dependencies (frontend + backend)
npm install
```

---

### 3. Configure environment variables

Copy the example env file and fill in your values:

```bash
cp .env.example .env
```

Open `.env` and set the following:

```env
# ── Database ────────────────────────────────────────────────────────────────
DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/retrotrack"

# ── Auth ────────────────────────────────────────────────────────────────────
JWT_SECRET="your-super-secret-jwt-key-change-this"

# ── ServiceNow ──────────────────────────────────────────────────────────────
SNOW_INSTANCE="your-org"           # e.g. mycompany (not the full URL)
SNOW_USER="api-user@company.com"
SNOW_PASS="your-servicenow-password"

# ── Jira (Atlassian Cloud) ──────────────────────────────────────────────────
JIRA_HOST="your-org.atlassian.net"
JIRA_EMAIL="your-email@company.com"
JIRA_API_TOKEN="your-jira-api-token"
# Generate at: https://id.atlassian.com/manage-profile/security/api-tokens

# ── Confluence (Atlassian Cloud) ────────────────────────────────────────────
CONFLUENCE_HOST="your-org.atlassian.net"     # Same as JIRA_HOST
CONFLUENCE_EMAIL="your-email@company.com"    # Same as JIRA_EMAIL
CONFLUENCE_TOKEN="your-jira-api-token"       # Same token works for both
CONFLUENCE_SPACE_KEY="ENG"                   # Target Confluence space key
```

---

### 4. Set up the database

```bash
# Run Prisma migrations to create the schema
npx prisma migrate dev --name init

# (Optional) Open Prisma Studio to inspect data
npx prisma studio
```

---

### 5. Start the development servers

**Option A — Start frontend and backend together:**
```bash
npm run dev
```

**Option B — Start separately:**
```bash
# Terminal 1 — Frontend (Vite, runs on http://localhost:5173)
npm run dev:frontend

# Terminal 2 — Backend (Express, runs on http://localhost:3001)
npm run dev:backend
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

**Admin login for local testing:**
- Username: `admin`
- Password: `retro123`
> ⚠️ Change this in `api/routes/auth.js` before going to production.

---

## 🔌 API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/auth/login` | None | Returns JWT on valid credentials |
| `GET` | `/api/retros` | None | List all retrospectives (filterable) |
| `POST` | `/api/retros` | Admin JWT | Create a new retrospective |
| `PUT` | `/api/retros/:id` | Admin JWT | Update an existing retrospective |
| `POST` | `/api/fetch-snow` | Admin JWT | Fetch incident data from ServiceNow |
| `POST` | `/api/fetch-jira` | Admin JWT | Fetch ticket data from Jira |
| `POST` | `/api/publish` | Admin JWT | Publish retrospective to Confluence |
| `GET` | `/api/health` | None | Health check — returns `{ status: "ok" }` |

---

## 🗄️ Database Schema

### retrospectives
| Column | Type | Description |
|---|---|---|
| id | UUID (PK) | Auto-generated |
| incident_id | VARCHAR(50) | ServiceNow INC number |
| jira_ticket | VARCHAR(50) | Jira issue key |
| release_version | VARCHAR(20) | e.g. v4.4.0 |
| title | TEXT | Incident title |
| impact | ENUM | Critical / High / Medium / Low |
| status | ENUM | Open / In Review / Closed |
| start_time | TIMESTAMPTZ | When incident began |
| resolution_time | TIMESTAMPTZ | When incident was resolved |
| mttr_minutes | INTEGER | Computed duration |
| affected_systems | TEXT | Comma-separated services |
| user_impact | TEXT | User impact description |
| rca | TEXT | Root cause analysis |
| contributing | TEXT | Contributing factors |
| lessons_learned | TEXT | Key lessons |
| sequence_narrative | TEXT | Free-text issue sequence |
| confluence_url | TEXT | Published Confluence page link |
| prepared_by | VARCHAR(100) | Release Manager name |
| created_at | TIMESTAMPTZ | Record creation time |
| updated_at | TIMESTAMPTZ | Last update time |

### retro_teams
| Column | Type | Description |
|---|---|---|
| id | UUID (PK) | Auto-generated |
| retro_id | UUID (FK) | → retrospectives.id |
| team_name | VARCHAR(100) | Team name |
| role | ENUM | assigned_owner / worked_on |
| commander | VARCHAR(100) | Incident Commander |
| tech_lead | VARCHAR(100) | Technical Lead |
| comms_lead | VARCHAR(100) | Communications Lead |

### action_items
| Column | Type | Description |
|---|---|---|
| id | UUID (PK) | Auto-generated |
| retro_id | UUID (FK) | → retrospectives.id |
| description | TEXT | Action item |
| owner | VARCHAR(100) | Person responsible |
| due_date | DATE | Target completion date |
| completed | BOOLEAN | Completion flag |

---

## 🚢 Deployment

### Frontend → Vercel

1. Go to [vercel.com](https://vercel.com) and click **Add New Project**
2. Import your GitHub repository
3. Set **Framework Preset** to `Vite`
4. Set **Root Directory** to `/` (or `src/` if frontend-only deploy)
5. Add all env variables from `.env` in the Vercel dashboard
6. Click **Deploy**

Every push to `main` will auto-deploy. Pull requests get a preview URL automatically.

---

### Backend → Railway

1. Go to [railway.app](https://railway.app) and click **New Project**
2. Select **Deploy from GitHub repo**
3. Choose your `retrotrack` repository
4. Set **Root Directory** to `api/`
5. Add all env variables in the Railway dashboard
6. Railway will detect Node.js and deploy automatically

---

### Database → Supabase (recommended for quick setup)

1. Go to [supabase.com](https://supabase.com) and create a new project
2. Copy the **Connection String** from Settings → Database
3. Paste it as `DATABASE_URL` in your `.env` and Railway env vars
4. Run `npx prisma migrate deploy` to apply the schema to production

---

## 🔄 CI/CD Pipeline (GitHub Actions)

The pipeline runs automatically on every push to `main`:

```
Push to main
    │
    ├── 1. Lint          ESLint checks
    ├── 2. Test          Unit tests
    ├── 3. Build         Vite production build
    ├── 4. DB Migrate    prisma migrate deploy
    ├── 5. Deploy FE     Vercel auto-deploys
    ├── 6. Deploy BE     Railway auto-deploys
    └── 7. Health Check  GET /api/health → must return 200
```

Set these **GitHub Secrets** (Settings → Secrets → Actions):

| Secret | Value |
|---|---|
| `DATABASE_URL` | Your production PostgreSQL URL |
| `JWT_SECRET` | Strong random string |
| `SNOW_INSTANCE` | ServiceNow subdomain |
| `SNOW_USER` | ServiceNow username |
| `SNOW_PASS` | ServiceNow password |
| `JIRA_HOST` | Atlassian host |
| `JIRA_EMAIL` | Atlassian email |
| `JIRA_API_TOKEN` | Atlassian API token |
| `CONFLUENCE_SPACE_KEY` | Target space key |
| `VERCEL_TOKEN` | From vercel.com/account/tokens |
| `RAILWAY_TOKEN` | From railway.app/account/tokens |

---

## 🔐 Authentication

- **Read-only users** — no login required; access Dashboard and Retro Log
- **Admin users** — login with username + password; full create/edit/publish access
- Auth uses **JWT** (JSON Web Token) — tokens expire after 8 hours
- Tokens are stored in memory only — never in localStorage

To change admin credentials, update `api/routes/auth.js`:

```js
// api/routes/auth.js
const ADMIN_USER = process.env.ADMIN_USER || "admin";
const ADMIN_PASS = process.env.ADMIN_PASS || "retro123"; // ← change this
```

Add `ADMIN_USER` and `ADMIN_PASS` to your `.env` for production.

---

## 🔗 Integration Setup

### ServiceNow API token
1. Log in to your ServiceNow instance
2. Go to **System OAuth → Application Registry** (or use Basic Auth)
3. Note your instance subdomain: `https://YOUR-INSTANCE.service-now.com`
4. Add `SNOW_INSTANCE`, `SNOW_USER`, `SNOW_PASS` to `.env`

### Jira + Confluence API token
1. Go to [id.atlassian.com/manage-profile/security/api-tokens](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Click **Create API token** — copy the value
3. Add to `.env` as `JIRA_API_TOKEN` (same token works for Confluence)

### Confluence Space Key
1. Open your Confluence space
2. The key is in the URL: `https://org.atlassian.net/wiki/spaces/ENG/` → key is `ENG`
3. Set `CONFLUENCE_SPACE_KEY=ENG` in `.env`

---

## 🚨 SLA Matrix Reference

| | P1 Critical | P2 High | P3 Medium | P4 Low |
|---|---|---|---|---|
| Acknowledge | 5 min | 10 min | 30 min | 4 hrs |
| Bridge open | Immediately | 10 min | Optional | No bridge |
| Mitigate | 30 min | 1 hr | 4 hrs | Next sprint |
| Resolve | 2 hrs | 4 hrs | 24 hrs | Next sprint |
| Postmortem | 48 hrs | 5 days | 2 weeks | Optional |

---

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make your changes and commit: `git commit -m "feat: describe your change"`
3. Push and open a Pull Request: `git push origin feature/your-feature`
4. Request review from the Release Management team

---

## 📄 Additional Documentation

- [`RetroTrack-Technical-Overview.docx`](./docs/RetroTrack-Technical-Overview.docx) — Full technical and workflow overview for team review
- Confluence space: `https://your-org.atlassian.net/wiki/spaces/ENG` *(update after first publish)*

---

## 📬 Support

For questions or issues, open a GitHub Issue or contact the Release Management team on Slack: `#retrotrack-support`

---

*RetroTrack v1.0 — Release Management Platform*  
*Maintained by the Platform Engineering & Release Management teams*
