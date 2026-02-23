# Deployment Guide

## Local Deployment
```bash
cp .env.example .env
docker compose up -d --build
```

## Fly.io Deployment
### API
```bash
fly launch --copy-config --config infra/fly/fly.api.toml
fly secrets set DATABASE_URL=... REDIS_URL=... STRIPE_SECRET_KEY=... STRIPE_WEBHOOK_SECRET=...
fly deploy --config infra/fly/fly.api.toml
```

### Web
```bash
fly launch --copy-config --config infra/fly/fly.web.toml
fly secrets set NEXT_PUBLIC_API_URL=https://<api-domain>
fly deploy --config infra/fly/fly.web.toml
```

## Railway Deployment
Use notes in `infra/railway/README.md`.

## CI/CD Recommendations
- Build and push API/web images on `main` merges.
- Run pytest and frontend type/lint checks as required gates.
- Deploy staging first, then promote to production.
