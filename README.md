# 🎯 Recruiter Pro AI - Intelligent Resume-Job Matching System

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An intelligent multi-agent system for automated resume-job matching using NLP, rule-based scoring, and LLM-powered explanations. Built for Egypt's tech market with bilingual support.

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Docker Deployment](#-docker-deployment)
- [Cloud Deployment](#-cloud-deployment)
- [API Documentation](#-api-documentation)
- [Project Structure](#-project-structure)
- [Configuration](#-configuration)
- [Testing](#-testing)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)

---

## 🌟 Overview

Recruiter Pro AI automates the resume screening process using a sophisticated 5-agent architecture:

- **Agent 1 (Parser)**: Extracts structured data from CVs (PDF, DOCX, TXT)
- **Agent 2 (Extractor)**: Advanced NLP for skills, experience, and education
- **Agent 3 (Matcher)**: Rule-based scoring with synonym matching and intelligent decisions
- **Agent 4 (Explainer)**: LLM-powered insights using Ollama (local) or OpenAI
- **Agent 5 (Analytics)**: Performance tracking and match history

### Key Metrics

| Metric                | Value                       |
| --------------------- | --------------------------- |
| **Job Templates**     | 500+ Egyptian tech jobs     |
| **Processing Speed**  | < 2 seconds per CV          |
| **Supported Formats** | PDF, DOCX, TXT              |
| **Languages**         | English, Arabic             |
| **Match Accuracy**    | Rule-based + LLM validation |

---

## ✨ Key Features

### 🤖 Core Capabilities

- ✅ Automated CV parsing with bilingual support (English/Arabic)
- ✅ Intelligent skill extraction with 60+ synonym mappings
- ✅ Rule-based scoring (skills 60%, experience 25%, education 15%)
- ✅ Three-tier decisions: SHORTLIST (70%+), REVIEW (40-69%), REJECT (<40%)
- ✅ LLM-enhanced explanations for hiring decisions
- ✅ Match history tracking with PostgreSQL
- ✅ Redis caching for performance optimization
- ✅ RESTful API with automatic documentation
- ✅ Streamlit web interface

### 🔒 Enterprise Features

- JSON-structured logging with rotation (50MB max, 5 backups)
- Pydantic input validation (max 50K chars, 1-50 top_k)
- Comprehensive error handling (400/503/500 status codes)
- Environment-based configuration
- Health checks and monitoring
- Docker + Docker Compose support
- Cloud deployment ready (Render, Heroku compatible)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    CLIENT APPLICATIONS                          │
│              (Streamlit UI / REST API Clients)                  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FASTAPI GATEWAY (Port 8000)                  │
│   Endpoints: /health, /jobs, /parse-profile, /match            │
└────────────────────────┬────────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Agent 1    │  │   Agent 2    │  │   Agent 3    │
│   Parser     │→ │  Extractor   │→ │   Matcher    │
│  (spaCy)     │  │   (NLP)      │  │ (Rule-based) │
└──────────────┘  └──────────────┘  └──────┬───────┘
                                           │
                  ┌────────────────────────┘
                  ▼
         ┌──────────────┐      ┌──────────────┐
         │   Agent 4    │      │   Agent 5    │
         │  Explainer   │      │  Analytics   │
         │  (LLM)       │      │ (History)    │
         └──────────────┘      └──────────────┘
                  │                    │
                  ▼                    ▼
         ┌──────────────┐      ┌──────────────┐
         │   Ollama     │      │  PostgreSQL  │
         │  (Local LLM) │      │  + Redis     │
         └──────────────┘      └──────────────┘
```

### Agent Responsibilities

1. **Agent 1 (RawParser)**: CV text → structured JSON
2. **Agent 2 (NLP_Extractor)**: Feature engineering, skill normalization
3. **Agent 3 (JobMatcher)**: Scoring + decision making (SHORTLIST/REVIEW/REJECT)
4. **Agent 4 (ExplanationAgent)**: LLM-generated HR insights
5. **Agent 5 (AnalyticsEngine)**: Match tracking and performance metrics

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL (or Supabase account)
- Upstash Redis account
- Git

### 1. Clone Repository

```bash
git clone https://github.com/Yahiaashry/Recruiter-Pro.git
cd Recruiter-Pro
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 3. Configure Environment

Create `.env` file:

```env
# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# Redis Cache
UPSTASH_REDIS_REST_URL=https://your-redis.upstash.io
UPSTASH_REDIS_REST_TOKEN=your-token-here

# Security
SECRET_KEY=your-secret-key-change-this

# Optional: LLM Configuration
OLLAMA_HOST=http://localhost:11434
OPENAI_API_KEY=your-openai-key  # Optional for Agent 4

# API Settings
LOG_LEVEL=INFO
API_DOCS_ENABLED=true
CACHE_TTL_SECONDS=3600
JOBS_DATA_PATH=data/json/jobs.json
```

### 4. Initialize Database

```bash
python init_db.py
```

### 5. Run the API

```bash
uvicorn src.api:app --reload --host 0.0.0.0 --port 8000
```

API available at: `http://localhost:8000`  
Docs at: `http://localhost:8000/docs`

### 6. Run Streamlit UI (Optional)

```bash
streamlit run streamlit_app/app.py
```

UI available at: `http://localhost:8501`

---

## 🐳 Docker Deployment

### Quick Start with Docker Compose

```bash
# Build and run all services
docker-compose up --build

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

Services included:

- **PostgreSQL**: Database on port 5432
- **Redis**: Cache on port 6379
- **Ollama**: Local LLM on port 11434
- **API**: FastAPI on port 8000
- **Streamlit**: UI on port 8501

### Single Container

```bash
# Build image
docker build -t recruiter-pro-ai .

# Run container
docker run -p 8000:8000 --env-file .env recruiter-pro-ai
```

### Environment Variables for Docker

```env
DATABASE_URL=postgresql://recruiter:recruiter_pass@postgres:5432/recruiter_db
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=redis_pass
OLLAMA_HOST=http://ollama:11434
LOG_LEVEL=INFO
CACHE_TTL_SECONDS=3600
```

---

## ☁️ Cloud Deployment (Render)

### Prerequisites

- GitHub account
- Render account (free tier available)
- Supabase PostgreSQL (free tier)
- Upstash Redis (free tier)

### Step 1: Prepare Repository

```bash
git add .
git commit -m "Deploy to Render"
git push origin main
```

### Step 2: Deploy to Render

1. Go to [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect GitHub repository
4. Configure:
   - **Name**: `recruiter-pro-api`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn src.api:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free

### Step 3: Set Environment Variables

Add in Render Dashboard → Environment:

```env
PYTHON_VERSION=3.11
DATABASE_URL=postgresql://user:pass@host.supabase.co:5432/postgres
UPSTASH_REDIS_REST_URL=https://your-redis.upstash.io
UPSTASH_REDIS_REST_TOKEN=your-token
SECRET_KEY=generate-strong-secret
LOG_LEVEL=INFO
API_DOCS_ENABLED=true
```

### Step 4: Initialize Database

```bash
# Run locally with production DB URL
DATABASE_URL="production-url" python init_db.py
```

### Alternative: Blueprint Deployment

Use `render.yaml` for automatic deployment:

1. Push code with `render.yaml`
2. In Render: "New +" → "Blueprint"
3. Select repository
4. Render auto-creates services

### Free Tier Limitations

- Service sleeps after 15 min inactivity
- First request takes 30-60s (cold start)
- 750 hours/month
- Shared resources

**Solution**: Use UptimeRobot to ping every 14 minutes

---

## 📚 API Documentation

### Base URL

- Local: `http://localhost:8000`
- Production: `https://your-app.onrender.com`

### Endpoints

#### Health Check

```bash
GET /health
```

Response:

```json
{
  "status": "healthy",
  "agents_loaded": {
    "agent1_parser": true,
    "agent2_extractor": true,
    "agent3_matcher": true,
    "agent4_explainer": true,
    "agent5_analytics": true
  },
  "llm_enabled": true,
  "jobs_loaded": 500
}
```

#### List Jobs

```bash
GET /jobs?limit=10
```

#### Parse Profile Only

```bash
POST /parse-profile
Content-Type: application/json

{
  "profile_text": "John Doe\nSoftware Engineer\nSkills: Python, FastAPI, Docker",
  "profile_id": "candidate_001"
}
```

#### Match Profile Against Jobs

```bash
POST /match
Content-Type: application/json

{
  "profile_text": "Senior Python Developer with 5 years experience...",
  "top_k": 5,
  "make_decisions": true,
  "profile_id": "candidate_123"
}
```

Response:

```json
{
  "profile_id": "John Doe",
  "total_jobs_scored": 500,
  "processing_time_seconds": 1.23,
  "top_matches": [
    {
      "job_id": "job_001",
      "job_title": "Senior Python Developer",
      "match_label": "SHORTLIST",
      "confidence": 85.5,
      "decision": "SHORTLIST",
      "explanation": "Strong match: 90% skill overlap, 5+ years experience...",
      "skill_match": {
        "matched_skills": ["Python", "FastAPI", "Docker"],
        "missing_skills": ["Kubernetes"],
        "skill_match_score": 90.0
      },
      "experience_match_score": 100.0,
      "ranking": 1
    }
  ]
}
```

### Interactive Docs

Visit `/docs` for Swagger UI with:

- Request/response schemas
- Try-it-out functionality
- Authentication (if enabled)
- Model definitions

---

## 📁 Project Structure

```
Recruiter-Pro/
├── .dockerignore          # Docker ignore patterns
├── .env.example          # Environment template
├── .gitignore            # Git ignore patterns
├── docker-compose.yml    # Multi-container orchestration
├── Dockerfile            # Container image definition
├── init_db.py           # Database initialization script
├── Procfile             # Heroku/Render deployment
├── render.yaml          # Render Blueprint config
├── requirements.txt      # Python dependencies
├── requirements_production.txt  # Production dependencies
├── runtime.txt          # Python version specification
├── README.md            # This file
├── DOCKER.md            # Docker guide
├── QUICKSTART.md        # Quick setup guide
├── RENDER_DEPLOYMENT.md # Cloud deployment guide
├── SERVICE_VERIFICATION.md  # Testing guide
├── GITHUB_READY.md      # GitHub publishing guide
│
├── config/              # Configuration files
│   └── decision_rules.yaml
│
├── data/                # Data files and datasets
│   ├── json/           # Job templates and structured data
│   │   └── jobs.json   # 500+ Egyptian tech jobs
│   ├── dictionaries/   # Skill canonicalization
│   └── test_arabic_cvs/ # Arabic CV samples
│
├── logs/                # Application logs (auto-created)
│   └── api.log         # JSON-formatted logs with rotation
│
├── ML/                  # Machine learning models (legacy)
│   ├── models/         # Trained models
│   └── src/            # ML training scripts
│
├── models/              # Model metadata
│   └── model_metadata.json
│
├── scripts/             # Utility scripts
│   ├── benchmark_cvs.py
│   ├── normalize_jobs.py
│   └── verify_*.py
│
├── src/                 # Main source code
│   ├── __init__.py
│   ├── api.py          # FastAPI application (PHASE 1 COMPLETE)
│   ├── ats_engine.py   # ATS scoring logic
│   ├── backend.py      # Legacy backend
│   ├── cache.py        # Redis caching (COMPLETE)
│   ├── database.py     # PostgreSQL operations (COMPLETE)
│   ├── match_history.py
│   │
│   ├── agents/         # Multi-agent system
│   │   ├── agent1_parser.py      # RawParser (CV → JSON)
│   │   ├── agent2.py              # NLP_Extractor
│   │   ├── agent3.py              # JobMatcher (match_and_decide)
│   │   └── agent4_explainer.py   # ExplanationGenerator (LLM)
│   │
│   └── utils/          # Utility modules
│       ├── arabic_mappings.py
│       ├── bilingual_skills.py
│       ├── skill_extraction.py
│       └── text_processing.py
│
├── streamlit_app/       # Streamlit web interface
│   ├── app.py
│   ├── match_helper.py
│   └── theme.py
│
└── tests/               # Test suite (PHASE 3 COMPLETE)
    ├── test_api.py     # API endpoint tests (30+ cases)
    ├── test_agent1.py
    ├── test_agent3.py
    ├── test_matching.py
    └── test_integration.py
```

---

## ⚙️ Configuration

### Environment Variables

| Variable                   | Required | Default                  | Description                              |
| -------------------------- | -------- | ------------------------ | ---------------------------------------- |
| `DATABASE_URL`             | Yes      | -                        | PostgreSQL connection string             |
| `UPSTASH_REDIS_REST_URL`   | No       | -                        | Redis REST API URL (optional)            |
| `UPSTASH_REDIS_REST_TOKEN` | No       | -                        | Redis authentication token               |
| `SECRET_KEY`               | Yes      | -                        | API secret key (generate strong random)  |
| `OLLAMA_HOST`              | No       | `http://localhost:11434` | Ollama LLM endpoint                      |
| `OPENAI_API_KEY`           | No       | -                        | OpenAI API key (Agent 4 fallback)        |
| `LOG_LEVEL`                | No       | `INFO`                   | Logging level (DEBUG/INFO/WARNING/ERROR) |
| `API_DOCS_ENABLED`         | No       | `true`                   | Enable/disable Swagger UI                |
| `CACHE_TTL_SECONDS`        | No       | `3600`                   | Cache expiration time                    |
| `JOBS_DATA_PATH`           | No       | `data/json/jobs.json`    | Job templates file                       |
| `CORS_ORIGINS`             | No       | `http://localhost:8501`  | Allowed CORS origins                     |

### Database Schema

Match history table (auto-created by `init_db.py`):

```sql
CREATE TABLE match_history (
    id SERIAL PRIMARY KEY,
    cv_text TEXT NOT NULL,
    job_id VARCHAR(100) NOT NULL,
    match_score FLOAT NOT NULL,
    matched_skills TEXT[],
    missing_skills TEXT[],
    created_at TIMESTAMP DEFAULT NOW()
);
```

### Redis Cache Keys

- `job_data:{job_id}` - Cached job information (TTL: 1 hour)
- `match_result:{cv_hash}:{job_id}` - Cached match results (TTL: 1 hour)
- `skills_extraction:{cv_hash}` - Cached extracted skills (TTL: 1 hour)

---

## 🧪 Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test Files

```bash
# API endpoint tests
pytest tests/test_api.py -v

# Agent tests
pytest tests/test_agent1.py -v
pytest tests/test_agent3.py -v

# Integration tests
pytest tests/test_integration.py -v
```

### Test Coverage

```bash
pytest tests/ --cov=src --cov-report=html
open htmlcov/index.html
```

### Manual API Testing

```bash
# Health check
curl http://localhost:8000/health

# List jobs
curl http://localhost:8000/jobs?limit=5

# Match profile
curl -X POST http://localhost:8000/match \
  -H "Content-Type: application/json" \
  -d '{
    "profile_text": "Python developer with 3 years experience in FastAPI",
    "top_k": 3
  }'
```

---

## 🔧 Troubleshooting

### Common Issues

#### 1. spaCy Model Not Found

```bash
# Download English model
python -m spacy download en_core_web_sm

# Verify installation
python -c "import spacy; nlp = spacy.load('en_core_web_sm'); print('OK')"
```

#### 2. Database Connection Error

```bash
# Test connection
python -c "import psycopg2; psycopg2.connect('$DATABASE_URL'); print('Connected')"

# Check firewall rules
telnet your-db-host 5432

# Initialize database
python init_db.py
```

#### 3. Redis Connection Error

```bash
# Test Upstash connection
curl -H "Authorization: Bearer $UPSTASH_REDIS_REST_TOKEN" \
  $UPSTASH_REDIS_REST_URL/ping

# Verify environment variables
echo $UPSTASH_REDIS_REST_URL
```

#### 4. Port Already in Use

```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :8000
kill -9 <PID>

# Use different port
uvicorn src.api:app --port 8001
```

#### 5. Ollama Not Running (Agent 4 LLM)

```bash
# Check Ollama status
curl http://localhost:11434/api/tags

# Start Ollama service
ollama serve

# Pull model (first time)
ollama pull llama3.2:3b

# Test model
ollama run llama3.2:3b "Hello"
```

#### 6. Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python version
python --version  # Should be 3.11+

# Verify environment
pip list
```

### Performance Issues

**Slow API Response:**

- Enable Redis caching (set `UPSTASH_REDIS_REST_URL`)
- Reduce `top_k` parameter in match requests
- Check database connection pooling
- Monitor logs for bottlenecks

**Memory Issues:**

- Limit concurrent requests
- Reduce batch sizes
- Check for memory leaks in logs
- Scale to larger instance (production)

### Logs and Debugging

```bash
# View application logs
tail -f logs/api.log

# View Docker logs
docker-compose logs -f api

# Enable debug mode
LOG_LEVEL=DEBUG uvicorn src.api:app --reload

# Test agent individually
python -c "from src.agents.agent1_parser import RawParser; p = RawParser(); print(p)"
```

---

## 🤝 Contributing

### Development Workflow

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Make changes and test: `pytest tests/ -v`
4. Commit changes: `git commit -m 'Add amazing feature'`
5. Push to branch: `git push origin feature/amazing-feature`
6. Open Pull Request

### Code Style

- Follow PEP 8 style guide
- Add docstrings to all functions/classes
- Write unit tests for new features
- Update README for API changes

### Running Tests Before Commit

```bash
# Run all tests
pytest tests/ -v

# Check code formatting
black src/ --check

# Check imports
isort src/ --check

# Type checking (optional)
mypy src/
```

---

## 📄 License

MIT License - See [LICENSE](LICENSE) file for details

---

## 🙏 Acknowledgments

- **NLP**: spaCy, NLTK
- **Web Framework**: FastAPI, Streamlit
- **Database**: PostgreSQL, Redis
- **LLM**: Ollama, LangChain
- **Deployment**: Render, Docker
- **Job Data**: Wuzzuf Egypt Tech Jobs (500+ templates)

---

## 📞 Support

- **GitHub Issues**: [Create an issue](https://github.com/Yahiaashry/Recruiter-Pro/issues)
- **Documentation**: This README
- **API Docs**: http://localhost:8000/docs (when running)

---

## 🎯 Development Status

✅ **Phase 1 Complete**: Core agent integration, field mapping, error handling  
✅ **Phase 3 Complete**: Input validation, JSON logging, comprehensive tests  
⏳ **Phase 2**: Manual testing (user responsibility)  
📋 **Phase 4**: Production features (Prometheus, rate limiting, Sentry)

**Status**: Production Ready  
**Version**: 1.0.0  
**Last Updated**: January 22, 2026

---

## 🚀 What's Next?

1. **Test the API**: Visit http://localhost:8000/docs
2. **Deploy to Cloud**: Follow cloud deployment section above
3. **Customize Jobs**: Edit `data/json/jobs.json`
4. **Add Skills**: Update `data/dictionaries/skills_canonical.json`
5. **Monitor Performance**: Check `logs/api.log`
6. **Scale Up**: Add Prometheus metrics and rate limiting (Phase 4)

**Happy Recruiting! 🎉**
