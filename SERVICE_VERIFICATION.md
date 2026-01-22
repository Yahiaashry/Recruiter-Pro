# ✅ Service Verification Guide

Comprehensive testing checklist for Recruiter Pro AI deployment.

## Quick Health Check

```bash
# Local
curl http://localhost:8000/health

# Production
curl https://your-app.onrender.com/health
```

Expected response:

```json
{
  "status": "healthy",
  "timestamp": "2026-01-22T...",
  "services": {
    "database": "connected",
    "redis": "connected",
    "api": "running"
  }
}
```

## Detailed Verification Steps

### 1. API Endpoints

#### Health Check

```bash
curl -X GET http://localhost:8000/health
```

#### API Documentation

```bash
# Open in browser
http://localhost:8000/docs
```

Should show interactive Swagger UI.

#### Root Endpoint

```bash
curl -X GET http://localhost:8000/
```

Expected:

```json
{
  "name": "Recruiter Pro AI API",
  "version": "1.0.0",
  "status": "running"
}
```

### 2. Database Connection

#### Test Query

```bash
curl -X GET http://localhost:8000/api/v1/match-history?limit=1
```

Should return match history or empty array.

#### Direct Database Check

```bash
python -c "
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
engine = create_engine(os.getenv('DATABASE_URL'))
with engine.connect() as conn:
    result = conn.execute(text('SELECT version()'))
    print(result.fetchone()[0])
"
```

### 3. Redis Connection

#### Test Cache

```bash
curl -X POST http://localhost:8000/api/v1/test-cache \
  -H "Content-Type: application/json" \
  -d '{"key": "test", "value": "hello"}'
```

#### Direct Redis Check

```bash
python -c "
import os
from redis import Redis
from dotenv import load_dotenv

load_dotenv()
r = Redis.from_url(os.getenv('UPSTASH_REDIS_REST_URL'))
r.ping()
print('Redis connected!')
"
```

### 4. Core Features

#### CV Matching

```bash
curl -X POST http://localhost:8000/api/v1/match \
  -H "Content-Type: application/json" \
  -d '{
    "cv_text": "Software Engineer with 5 years Python experience",
    "job_id": "1"
  }'
```

Expected: Match score, skills analysis, recommendations.

#### Job Listing

```bash
curl -X GET http://localhost:8000/api/v1/jobs?limit=10
```

Expected: Array of job listings.

#### Skills Extraction

```bash
curl -X POST http://localhost:8000/api/v1/extract-skills \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Experienced in Python, FastAPI, Docker, PostgreSQL"
  }'
```

Expected: Array of extracted skills.

### 5. Performance Tests

#### Response Time

```bash
time curl http://localhost:8000/health
```

Should be < 200ms for local, < 1s for production.

#### Load Test (Apache Bench)

```bash
# Install: apt-get install apache2-utils

# 100 requests, 10 concurrent
ab -n 100 -c 10 http://localhost:8000/health
```

#### Stress Test (Optional)

```bash
# Install: pip install locust

# Create locustfile.py
cat > locustfile.py << 'EOF'
from locust import HttpUser, task, between

class APIUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def health_check(self):
        self.client.get("/health")

    @task(3)
    def match_cv(self):
        self.client.post("/api/v1/match", json={
            "cv_text": "Software Engineer",
            "job_id": "1"
        })
EOF

# Run
locust --host=http://localhost:8000
```

### 6. Security Checks

#### CORS Headers

```bash
curl -H "Origin: http://example.com" \
  -H "Access-Control-Request-Method: POST" \
  -X OPTIONS http://localhost:8000/api/v1/match -v
```

Check for proper CORS headers.

#### API Rate Limiting (if implemented)

```bash
# Send multiple requests quickly
for i in {1..20}; do
  curl http://localhost:8000/health
done
```

Should get rate limit response if configured.

#### SQL Injection Test

```bash
curl -X GET "http://localhost:8000/api/v1/jobs?id=1' OR '1'='1"
```

Should be properly escaped/rejected.

### 7. Error Handling

#### 404 Not Found

```bash
curl -X GET http://localhost:8000/nonexistent
```

Expected: Proper 404 response.

#### 422 Validation Error

```bash
curl -X POST http://localhost:8000/api/v1/match \
  -H "Content-Type: application/json" \
  -d '{"invalid": "data"}'
```

Expected: 422 with validation error details.

#### 500 Internal Error

Simulate by temporarily breaking database connection.

### 8. Logging Verification

#### Check Logs

```bash
# Local
tail -f logs/app.log

# Render
# View in Dashboard → Logs
```

Should see:

- Request logs
- Response times
- Error traces
- Database queries

#### Log Levels

```bash
# Should see INFO, WARNING, ERROR
grep "ERROR" logs/app.log
```

### 9. Data Integrity

#### Match History Storage

```bash
# Create a match
curl -X POST http://localhost:8000/api/v1/match \
  -H "Content-Type: application/json" \
  -d '{
    "cv_text": "Test CV",
    "job_id": "1"
  }'

# Verify it's stored
curl -X GET http://localhost:8000/api/v1/match-history?limit=1
```

Should return the match you just created.

#### Cache Consistency

```bash
# First request (cache miss)
time curl -X GET http://localhost:8000/api/v1/jobs

# Second request (cache hit)
time curl -X GET http://localhost:8000/api/v1/jobs
```

Second request should be faster.

### 10. Streamlit UI (if deployed)

#### Load UI

```bash
# Local
open http://localhost:8501

# Check responsiveness
# Upload CV
# Select job
# View results
```

## Automated Test Suite

Run full test suite:

```bash
# Unit tests
pytest tests/ -v

# Integration tests
pytest tests/test_integration.py -v

# API tests
pytest tests/test_api.py -v

# Coverage report
pytest --cov=src tests/
```

## Production Checklist

- [ ] Health endpoint returns 200
- [ ] Database connection successful
- [ ] Redis connection successful
- [ ] API documentation accessible
- [ ] All core endpoints working
- [ ] Error handling proper
- [ ] Logging configured
- [ ] Performance acceptable (<1s response)
- [ ] CORS configured correctly
- [ ] Environment variables set
- [ ] Secrets not exposed
- [ ] SSL/HTTPS enabled
- [ ] Database migrations applied
- [ ] Cache working
- [ ] Rate limiting (if configured)
- [ ] Monitoring active
- [ ] Backup strategy in place

## Monitoring Setup

### Uptime Monitoring

Use services like:

- UptimeRobot (free)
- Pingdom
- StatusCake

Configure to ping `/health` every 5 minutes.

### Error Tracking

Consider:

- Sentry (error tracking)
- LogRocket (session replay)
- New Relic (APM)

### Metrics Dashboard

Track:

- Request rate
- Response time (p50, p95, p99)
- Error rate
- Database query time
- Cache hit rate
- Memory/CPU usage

## Troubleshooting Common Issues

### Service Not Responding

```bash
# Check if running
ps aux | grep uvicorn

# Check port
netstat -tulpn | grep 8000

# Check logs
tail -f logs/app.log
```

### Database Connection Failed

```bash
# Test connection
psql $DATABASE_URL -c "SELECT 1"

# Check firewall
telnet db-host 5432
```

### Redis Connection Failed

```bash
# Test connection
redis-cli -u $UPSTASH_REDIS_REST_URL ping

# Check credentials
echo $UPSTASH_REDIS_REST_TOKEN
```

### Slow Performance

```bash
# Check database indexes
# Check slow queries
# Review cache configuration
# Profile code with cProfile
```

## Success Criteria

✅ All endpoints return 2xx status  
✅ Response time < 1 second  
✅ Zero 5xx errors  
✅ Database queries optimized  
✅ Cache hit rate > 80%  
✅ Memory usage stable  
✅ No memory leaks  
✅ Logs show no errors  
✅ Tests pass 100%  
✅ Security scans clean

## Next Steps

- Set up continuous monitoring
- Configure alerts for downtime
- Plan scaling strategy
- Document API changes
- Set up CI/CD pipeline
- Regular security audits

## Support

If issues persist:

1. Check logs first
2. Review documentation
3. Test locally
4. Open GitHub issue with:
   - Error messages
   - Steps to reproduce
   - Environment details
   - Logs excerpt
