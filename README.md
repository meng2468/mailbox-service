# Mailbox Service

A private email-to-markdown service. Receives emails via Cloudflare Email Routing, stores them as markdown files.

## Architecture

```
Sender → *@maltemeng.com → Cloudflare Email Routing → Email Worker
  → POST https://maltemeng.com/mail/incoming → FastAPI (port 5000)
  → ~/mailbox/YYYY-MM-DD_HH-MM-SS_subject.md
```

## Setup

### 1. Start the service

```bash
cp .env.example .env
# Edit .env with your secret
docker compose up -d --build
```

### 2. Add Traefik route

Copy route config to your Traefik routes directory to expose `/mail/` on your domain.

### 3. Deploy the Cloudflare Worker

```bash
cd worker
npm install
wrangler secret put MAILBOX_SECRET  # enter same secret as .env
npm run deploy
```

### 4. Enable Cloudflare Email Routing

1. Go to Cloudflare Dashboard → your domain → Email Routing
2. Enable Email Routing (adds MX records automatically)
3. Create a routing rule: catch-all or specific address → route to `mailbox-worker`

## API

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| POST | `/mail/incoming` | `X-Mailbox-Secret` header | Receive email from CF Worker |
| GET | `/mail/messages` | `?key=SECRET` | List all messages |
| GET | `/mail/messages/{filename}` | `?key=SECRET` | Read a specific message |
| GET | `/mail/health` | None | Health check |

## Markdown format

```markdown
---
from: sender@example.com
to: mail@maltemeng.com
subject: Hello there
date: 2026-02-23T14:30:00Z
---

Email body content here...
```
