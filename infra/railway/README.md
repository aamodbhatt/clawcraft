# Railway Deploy Notes

1. Create separate Railway services for `api` and `web`.
2. Point each service at the corresponding Dockerfile:
   - API: `apps/api/Dockerfile`
   - Web: `apps/web/Dockerfile`
3. Provision Postgres + Redis plugins on Railway.
4. Configure environment variables:
   - `DATABASE_URL`
   - `REDIS_URL`
   - `STRIPE_SECRET_KEY`
   - `STRIPE_WEBHOOK_SECRET`
   - `NEXT_PUBLIC_API_URL`
5. Mount `claws/` as a read-only volume or bake into image during CI.
