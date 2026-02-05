# Deployment Guide

This guide covers deploying the AI Voice Detection API to various cloud platforms.

## Prerequisites

- Git repository with your code
- Docker installed (for containerized deployments)
- Cloud platform account

## Option 1: Railway (Easiest)

Railway offers one-click deployment from GitHub.

### Steps:

1. Push your code to GitHub
2. Go to [railway.app](https://railway.app)
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Railway will auto-detect the Dockerfile
6. Set environment variables if needed
7. Deploy!

### Configuration:

- **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Health Check**: `/health`

## Option 2: DigitalOcean App Platform

### Steps:

1. Push code to GitHub
2. Go to DigitalOcean → Apps → Create App
3. Connect GitHub repository
4. Configure:
   - **Type**: Web Service
   - **Build Command**: `pip install -r requirements.txt`
   - **Run Command**: `uvicorn main:app --host 0.0.0.0 --port 8080`
   - **Port**: 8080

### Pricing:
- Basic: $5/month
- Professional: $12/month (recommended)

## Option 3: AWS EC2

### Steps:

1. Launch EC2 instance (t2.medium or larger)
2. SSH into instance
3. Install dependencies:

```bash
sudo apt update
sudo apt install -y python3-pip python3-venv libsndfile1 ffmpeg
```

4. Clone repository:

```bash
git clone https://github.com/yourusername/voice-detection-api.git
cd voice-detection-api
```

5. Set up virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

6. Run with systemd:

Create `/etc/systemd/system/voice-api.service`:

```ini
[Unit]
Description=Voice Detection API
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/voice-detection-api
Environment="PATH=/home/ubuntu/voice-detection-api/venv/bin"
ExecStart=/home/ubuntu/voice-detection-api/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable voice-api
sudo systemctl start voice-api
```

7. Set up Nginx reverse proxy (optional but recommended)

## Option 4: Docker Deployment

### Build and run locally:

```bash
docker build -t voice-detection-api .
docker run -p 8000:8000 voice-detection-api
```

### Or use docker-compose:

```bash
docker-compose up -d
```

### Push to Docker Hub:

```bash
docker tag voice-detection-api yourusername/voice-detection-api
docker push yourusername/voice-detection-api
```

## Option 5: Heroku

### Steps:

1. Install Heroku CLI
2. Login: `heroku login`
3. Create app: `heroku create your-app-name`
4. Add buildpacks:

```bash
heroku buildpacks:add --index 1 https://github.com/jonathanong/heroku-buildpack-ffmpeg-latest.git
heroku buildpacks:add --index 2 heroku/python
```

5. Create `Procfile`:

```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

6. Deploy:

```bash
git push heroku main
```

7. Scale: `heroku ps:scale web=1`

## Option 6: Google Cloud Run

### Steps:

1. Install Google Cloud SDK
2. Build container:

```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/voice-detection-api
```

3. Deploy:

```bash
gcloud run deploy voice-detection-api \
  --image gcr.io/PROJECT_ID/voice-detection-api \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 1Gi
```

## Security Considerations

### 1. Change the API Key

Update `main.py`:

```python
API_KEY = os.environ.get("API_KEY", "your-secure-key-here")
```

Set as environment variable in your deployment platform.

### 2. Enable HTTPS

Most cloud platforms provide HTTPS automatically. For EC2:
- Use Let's Encrypt with Certbot
- Configure Nginx with SSL

### 3. Rate Limiting

Add rate limiting to prevent abuse:

```bash
pip install slowapi
```

Update `main.py`:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/api/voice-detection")
@limiter.limit("10/minute")
async def detect_voice(...):
    ...
```

### 4. CORS Configuration

For production, restrict CORS:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific domains
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)
```

## Performance Optimization

### 1. Caching

Add Redis for caching results:

```bash
pip install redis
```

### 2. Load Balancing

Use cloud platform's load balancer for horizontal scaling.

### 3. Async Processing

For large files, use background tasks:

```python
from fastapi import BackgroundTasks

@app.post("/api/voice-detection")
async def detect_voice(background_tasks: BackgroundTasks, ...):
    background_tasks.add_task(process_audio, ...)
```

## Monitoring

### 1. Health Checks

Already implemented at `/health`

### 2. Logging

Add structured logging:

```python
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### 3. Error Tracking

Add Sentry:

```bash
pip install sentry-sdk
```

```python
import sentry_sdk
sentry_sdk.init(dsn="your-sentry-dsn")
```

## Cost Estimates

| Platform | Monthly Cost | Specs |
|----------|-------------|-------|
| Railway | $5-20 | 512MB-2GB RAM |
| DigitalOcean | $12-24 | 1-2GB RAM |
| Heroku | $7-25 | 512MB-2GB RAM |
| AWS EC2 | $10-50 | t2.medium-large |
| Google Cloud Run | Pay per use | Auto-scaling |

## Recommended Setup for Production

1. **Platform**: DigitalOcean or Railway
2. **Size**: 1-2GB RAM minimum
3. **Features**:
   - HTTPS enabled
   - Environment variables for API key
   - Health monitoring
   - Auto-restart on failure
   - Daily backups

## Testing Deployment

After deployment, test with:

```bash
curl -X POST https://your-domain.com/api/voice-detection \
  -H "Content-Type: application/json" \
  -H "x-api-key: your-api-key" \
  -d '{
    "language": "English",
    "audioFormat": "mp3",
    "audioBase64": "YOUR_BASE64_HERE"
  }'
```

## Troubleshooting

### Memory Issues
- Increase instance size
- Add swap space
- Optimize audio processing

### Slow Response
- Use smaller audio files
- Add caching
- Scale horizontally

### Build Failures
- Check Python version (3.10+)
- Ensure all dependencies in requirements.txt
- Check system dependencies (ffmpeg, libsndfile1)

## Support

For deployment issues, check:
- Cloud platform documentation
- Application logs
- Health check endpoint
