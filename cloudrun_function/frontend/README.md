# Frontend (placeholder)

The React frontend was developed by **J** (teammate). Its implementation has been
removed from this public repository; only the deployment setup is kept:

- `Dockerfile` - multi-stage build (Vite build -> nginx) for Cloud Run
- `nginx.conf` - serves the SPA on port 8080
- `src/config.js` - runtime config read from `VITE_*` env vars (see `.env.example`)

```bash
cp .env.example .env.local   # fill in values from `terraform output`
docker build -t <region>-docker.pkg.dev/<gcp-project>/ecolens/frontend:latest .
```
