# 🚀 Quickstart Guide - Recruiter Pro AI

Get up and running in 5 minutes!

## Prerequisites

- Python 3.11+
- Git
- PostgreSQL database (or Supabase account)
- Upstash Redis account

## Quick Setup

### 1. Clone & Install

```bash
git clone <your-repo-url>
cd Recruiter-Pro-AI-main
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
DATABASE_URL=postgresql://user:pass@host:5432/dbname
UPSTASH_REDIS_REST_URL=https://your-redis-url.upstash.io
UPSTASH_REDIS_REST_TOKEN=your-token-here
SECRET_KEY=your-secret-key-change-this
```

### 3. Initialize Database

```bash
python init_db.py
```

### 4. Run the API

```bash
uvicorn src.api:app --reload
```

API will be available at: `http://localhost:8000`
Docs at: `http://localhost:8000/docs`

### 5. Run Streamlit UI (Optional)

```bash
streamlit run streamlit_app/app.py
```

UI will be available at: `http://localhost:8501`

## Test the API

```bash
curl http://localhost:8000/health
```

Or visit the interactive docs: `http://localhost:8000/docs`

## Next Steps

- 📖 Read [README.md](README.md) for full documentation
- 🐳 See [DOCKER.md](DOCKER.md) for Docker deployment
- ☁️ See [RENDER_DEPLOYMENT.md](RENDER_DEPLOYMENT.md) for cloud deployment
- 🔧 Check [SERVICE_VERIFICATION.md](SERVICE_VERIFICATION.md) for testing

## Troubleshooting

### Port already in use

```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :8000
kill -9 <PID>
```

### Database connection issues

- Verify DATABASE_URL is correct
- Check firewall rules
- Ensure database is running

### Redis connection issues

- Verify Upstash credentials
- Check network connectivity
- Verify REST API is enabled

## Need Help?

Open an issue on GitHub or check the documentation files.
