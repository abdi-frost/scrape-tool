## Goal: Build a lead generation system that automatically discovers outdated websites, stores them in MongoDB, and provides a live dashboard + daily updates.

### Core Functions

1. Auto-generate queries (footprints + niche + location combos)

2. Scrape DuckDuckGo (or free directories)

3. Deduplicate and store in MongoDB

4. Display live stats + latest URLs on Next.js dashboard

5. Automate daily discovery using cron jobs

6. Target Market: Freelance or small businesses in high-income countries (US, Canada, UK, Australia, etc.)


┌───────────────────┐
│ Query Generator   │
│ (Python Script)   │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ DuckDuckGo Scraper│
│ / Directory Scraper│
└─────────┬─────────┘
          ▼
┌───────────────────┐
│ MongoDB Atlas     │
│ (Stores websites, │
│ queries, logs)    │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ Next.js Dashboard │
│ (Vercel Hosting)  │
│ - Stats           │
│ - Live URL feed   │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│ Vercel Cron Job   │
│ Calls /api/cron   │
│ daily/hourly      │
└───────────────────┘


Mongodb Schema
```ts
{
  "url": "https://example.com",
  "query": "Powered by WordPress dentist Texas",
  "source": "duckduckgo",
  "scraped_at": "2025-12-13T08:00:00Z",
  "day": "2025-12-13",
  "status": "new"  // can be used for auditing
}
```
Query
```sql
{
  "query": "Powered by WordPress dentist Texas",
  "last_run": null,
  "run_count": 0
}
```

Scrape Logs
```bash
{
  "query": "Powered by WordPress dentist Texas",
  "run_at": "2025-12-13T08:00:00Z",
  "new_sites": 15,
  "errors": 0
}
```

### Tasks

- [ ] Step 1 — Setup
    - [x] Create MongoDB Atlas free cluster
    - [ ] Setup Next.js project on Vercel
    - [x] Configure MongoDB connection string (store in env)
- [ ] Step 2 — Query Generator
    - [ ] Implement Python script to combine footprints, niches, locations
    - [ ] Store generated queries in MongoDB `queries` collection
    - [ ] Add `last_run` and `run_count` fields
- [ ] Step 3 — Scraper
    - [ ] Implement scraper (Python or Node.js serverless)
    - [ ] Scrape DuckDuckGo or free directories
    - [ ] Deduplicate and normalize URLs
    - [ ] Save results to `websites` collection with audit fields
- [ ] Step 4 — Dashboard
    - [ ] Add API routes: `/api/stats` (total, today) and `/api/latest` (latest URLs)
    - [ ] Build dashboard page showing stats + scrolling table of URLs
    - [ ] Deploy dashboard to Vercel
- [ ] Step 5 — Automation
    - [ ] Create Vercel cron route `/api/cron/scrape`
    - [ ] Schedule daily/hourly runs
    - [ ] Log runs to `scrape_logs` collection and handle errors
- [ ] Step 6 — Optional Enhancements
    - [ ] Normalize URLs (strip params, consistent scheme, lowercase)
    - [ ] Filter by country / TLD
    - [ ] Add simple audit score: mobile-friendly / HTTPS / speed
    - [ ] Implement outreach/status workflow (e.g., `status`: new/ contacted/ignored)
- [ ] Validation & Maintenance
    - [ ] Run end-to-end test scrape and verify DB records
    - [ ] Monitor cron runs and dashboard health
    - [ ] Add alerts for errors or unusual drops in results
