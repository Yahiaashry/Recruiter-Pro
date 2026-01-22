# ☁️ Render Deployment Guide

Deploy Recruiter Pro AI to Render cloud platform.

## Prerequisites

- GitHub account
- Render account (free tier available)
- PostgreSQL database (Supabase/Render)
- Upstash Redis account

## Step-by-Step Deployment

### 1. Prepare Repository

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

### 2. Create Render Account

1. Go to [render.com](https://render.com)
2. Sign up with GitHub
3. Authorize Render to access your repositories

### 3. Deploy Web Service

1. Click "New +" → "Web Service"
2. Connect your GitHub repository
3. Configure:
   - **Name**: `recruiter-pro-api`
   - **Region**: Frankfurt (or closest to you)
   - **Branch**: `main`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn src.api:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free

### 4. Set Environment Variables

In Render Dashboard → Environment:

```env
PYTHON_VERSION=3.11
LOG_LEVEL=INFO
API_DOCS_ENABLED=true
CACHE_TTL_SECONDS=3600
JOBS_DATA_PATH=data/json/jobs.json

# Secrets (click "Add Secret")
DATABASE_URL=postgresql://user:pass@host:5432/dbname
UPSTASH_REDIS_REST_URL=https://your-redis.upstash.io
UPSTASH_REDIS_REST_TOKEN=your-token-here
SECRET_KEY=generate-strong-secret-key
```

### 5. Deploy

1. Click "Create Web Service"
2. Render will automatically:
   - Clone your repo
   - Install dependencies
   - Start your app
3. Wait 5-10 minutes for first deploy

### 6. Verify Deployment

Once deployed, visit:

- Health check: `https://your-app.onrender.com/health`
- API docs: `https://your-app.onrender.com/docs`

## Alternative: Deploy via render.yaml

Render can auto-deploy using the `render.yaml` file:

1. Push `render.yaml` to your repo
2. In Render Dashboard: "New +" → "Blueprint"
3. Select your repository
4. Render reads `render.yaml` and creates services
5. Add environment secrets manually

## Database Setup (Supabase)

### Option 1: Supabase (Recommended for Free Tier)

1. Go to [supabase.com](https://supabase.com)
2. Create new project
3. Get connection string from Settings → Database
4. Format: `postgresql://postgres:[password]@[host]:5432/postgres`
5. Run init script:

```bash
python init_db.py
```

### Option 2: Render PostgreSQL

1. In Render: "New +" → "PostgreSQL"
2. Create database
3. Copy "External Database URL"
4. Add to environment variables

## Redis Setup (Upstash)

1. Go to [upstash.com](https://upstash.com)
2. Create Redis database
3. Select region close to your Render service
4. Get REST URL and Token from Dashboard
5. Add to Render environment variables

## Post-Deployment

### Initialize Database

Option 1: Run locally against production DB:

```bash
DATABASE_URL="your-prod-db-url" python init_db.py
```

Option 2: Use Render Shell:

1. Go to your service → Shell
2. Run: `python init_db.py`

### Monitor Logs

In Render Dashboard:

- Click your service
- Go to "Logs" tab
- Monitor real-time application logs

### Custom Domain (Optional)

1. Go to service → Settings
2. Add custom domain
3. Update DNS records as instructed

## Automatic Deploys

Render automatically deploys when you push to `main`:

```bash
git add .
git commit -m "Update feature"
git push origin main
```

Render will:

- Detect the push
- Run build command
- Deploy new version
- Zero-downtime deployment

## Rollback

If deployment fails:

1. Go to service → Events
2. Find previous successful deploy
3. Click "Rollback to this version"

## Monitoring & Scaling

### Free Tier Limitations

- Service sleeps after 15 min inactivity
- 750 hours/month
- Shared CPU/RAM

### Upgrade for Production

- No sleep
- Persistent instances
- More resources
- Better performance

### Metrics

- View in Dashboard: CPU, Memory, Network
- Set up alerts for errors
- Monitor response times

## Troubleshooting

### Build Fails

Check logs for:

- Missing dependencies in `requirements.txt`
- Python version mismatch
- System package issues

Solution:

```bash
# Test locally first
pip install -r requirements.txt
uvicorn src.api:app --host 0.0.0.0 --port 8000
```

### Service Crashes

Common causes:

- Database connection failure
- Missing environment variables
- Redis connection issues

Check:

1. Logs tab for error messages
2. Environment variables are set
3. Database is accessible
4. Redis credentials are correct

### Slow Cold Starts (Free Tier)

Free tier services sleep after inactivity:

- First request takes 30-60s
- Upgrade to paid plan to eliminate

Workaround:

- Use cron job to ping every 14 min
- Use UptimeRobot or similar

### Database Connection Timeout

Increase timeout in database connection:

```python
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
)
```

## Cost Optimization

### Free Tier Strategy

- Use Supabase free tier for DB
- Use Upstash free tier for Redis
- Keep service on Render free tier
- Total cost: $0/month

### Production Recommendations

- Render Starter: $7/month
- Supabase Pro: $25/month (if needed)
- Upstash paid: $10+/month (if needed)

## Security Checklist

- ✅ Use environment variables for secrets
- ✅ Never commit `.env` file
- ✅ Use strong SECRET_KEY
- ✅ Enable HTTPS (automatic on Render)
- ✅ Restrict CORS origins
- ✅ Keep dependencies updated
- ✅ Use database connection pooling
- ✅ Implement rate limiting

## CI/CD Pipeline

For advanced workflow:

1. GitHub Actions for tests
2. Auto-deploy on passing tests
3. Environment branches (dev/staging/prod)

Example `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Render
on:
  push:
    branches: [main]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - run: pip install -r requirements.txt
      - run: pytest tests/
```

## Support

- Render Docs: https://render.com/docs
- Render Community: https://community.render.com
- Status Page: https://status.render.com

## Next Steps

- Verify deployment: [SERVICE_VERIFICATION.md](SERVICE_VERIFICATION.md)
- Monitor performance
- Set up custom domain
- Configure alerts
- Plan scaling strategy
