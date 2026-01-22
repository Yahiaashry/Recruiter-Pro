# 🐳 Docker Deployment Guide

Run Recruiter Pro AI using Docker containers.

## Prerequisites

- Docker 20.10+
- Docker Compose 2.0+

## Quick Start

### 1. Build and Run

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`

### 2. Run in Background

```bash
docker-compose up -d
```

### 3. View Logs

```bash
docker-compose logs -f
```

### 4. Stop Services

```bash
docker-compose down
```

## Single Container (API Only)

### Build Image

```bash
docker build -t recruiter-pro-ai .
```

### Run Container

```bash
docker run -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  recruiter-pro-ai
```

## Environment Variables

Create a `.env` file with:

```env
DATABASE_URL=postgresql://user:pass@host:5432/dbname
UPSTASH_REDIS_REST_URL=https://your-redis.upstash.io
UPSTASH_REDIS_REST_TOKEN=your-token
SECRET_KEY=your-secret-key
LOG_LEVEL=INFO
API_DOCS_ENABLED=true
```

## Docker Compose Configuration

The `docker-compose.yml` includes:

- **API Service**: FastAPI backend on port 8000
- **Streamlit Service**: UI on port 8501
- **Health Checks**: Automatic service monitoring
- **Volumes**: Persistent data and logs
- **Restart Policy**: Auto-restart on failure

## Health Check

```bash
curl http://localhost:8000/health
```

Or check container health:

```bash
docker ps
```

Look for "healthy" status.

## Troubleshooting

### Container won't start

```bash
docker-compose logs api
```

### Port already in use

```bash
# Change ports in docker-compose.yml
ports:
  - "8001:8000"  # Use different host port
```

### Rebuild after code changes

```bash
docker-compose up --build --force-recreate
```

### Clear all containers and volumes

```bash
docker-compose down -v
docker system prune -a
```

## Production Deployment

For production, consider:

1. Use `.dockerignore` to exclude unnecessary files
2. Multi-stage builds for smaller images
3. Non-root user for security
4. External database (not in container)
5. Container orchestration (Kubernetes/ECS)
6. Load balancer for scaling
7. Monitoring and logging solutions

## Docker Image Size Optimization

Current image is based on `python:3.11-slim`:

- Base image: ~180MB
- With dependencies: ~600MB
- Total size: ~800MB

To reduce further:

- Use Alpine Linux base
- Remove build dependencies after install
- Use multi-stage builds

## Security Best Practices

1. Never commit `.env` file
2. Use Docker secrets for sensitive data
3. Scan images for vulnerabilities
4. Keep base images updated
5. Use specific version tags (not `latest`)
6. Limit container resources
7. Run as non-root user

## Additional Commands

```bash
# View container stats
docker stats

# Execute command in running container
docker-compose exec api bash

# View container processes
docker-compose top

# Pull latest images
docker-compose pull

# Remove unused images
docker image prune -a
```

## Next Steps

- Deploy to cloud: See [RENDER_DEPLOYMENT.md](RENDER_DEPLOYMENT.md)
- Test services: See [SERVICE_VERIFICATION.md](SERVICE_VERIFICATION.md)
- GitHub setup: See [GITHUB_READY.md](GITHUB_READY.md)
