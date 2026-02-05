# Quick Start Guide

Get your AI Voice Detection API running in 5 minutes!

## Prerequisites

- Python 3.10 or higher
- pip (Python package installer)
- 2GB free disk space

## Installation Steps

### 1. Clone or Download the Project

```bash
# If you have git
git clone <repository-url>
cd voice-detection-api

# Or extract the ZIP file and navigate to the directory
```

### 2. Create Virtual Environment (Recommended)

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Note**: This may take 5-10 minutes as it downloads ML libraries.

**If you encounter errors:**
- **macOS**: Install Xcode Command Line Tools: `xcode-select --install`
- **Linux**: Install system packages: `sudo apt-get install libsndfile1 ffmpeg`
- **Windows**: Install Microsoft C++ Build Tools

### 4. Start the Server

```bash
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 5. Test the API

**Option A: Use the Web Interface**

Open your browser and go to:
```
http://localhost:8000/docs
```

This opens the interactive API documentation where you can test requests.

**Option B: Use the Test Script**

In a new terminal (keep the server running):

```bash
python test_api.py
```

**Option C: Use cURL**

First, encode an audio file:

```bash
# On macOS/Linux
base64 -i your_audio.mp3 -o audio_base64.txt

# On Windows (PowerShell)
[Convert]::ToBase64String([IO.File]::ReadAllBytes("your_audio.mp3")) > audio_base64.txt
```

Then make a request:

```bash
curl -X POST http://localhost:8000/api/voice-detection \
  -H "Content-Type: application/json" \
  -H "x-api-key: sk_test_123456789" \
  -d '{
    "language": "English",
    "audioFormat": "mp3",
    "audioBase64": "'"$(cat audio_base64.txt)"'"
  }'
```

## Expected Response

```json
{
  "status": "success",
  "language": "English",
  "classification": "AI_GENERATED",
  "confidenceScore": 0.87,
  "explanation": "Detected unnatural pitch consistency, robotic speech patterns"
}
```

## Configuration

### Change API Key

Edit `main.py` (line 26):

```python
API_KEY = "your-secret-key-here"
```

### Change Port

Edit `main.py` (last line):

```python
uvicorn.run("main:app", host="0.0.0.0", port=8080)  # Changed to 8080
```

## Testing with Different Languages

### Tamil
```json
{
  "language": "Tamil",
  "audioFormat": "mp3",
  "audioBase64": "..."
}
```

### Hindi
```json
{
  "language": "Hindi",
  "audioFormat": "mp3",
  "audioBase64": "..."
}
```

### Malayalam
```json
{
  "language": "Malayalam",
  "audioFormat": "mp3",
  "audioBase64": "..."
}
```

### Telugu
```json
{
  "language": "Telugu",
  "audioFormat": "mp3",
  "audioBase64": "..."
}
```

## Common Issues & Solutions

### Issue: "Module not found" errors

**Solution:**
```bash
# Make sure virtual environment is activated
# On macOS/Linux: source venv/bin/activate
# On Windows: venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Port already in use"

**Solution:**
```bash
# Find and kill process on port 8000
# On macOS/Linux:
lsof -ti:8000 | xargs kill -9

# On Windows:
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F

# Or change the port in main.py
```

### Issue: Audio processing errors

**Solution:**
```bash
# Install system dependencies

# Ubuntu/Debian:
sudo apt-get update
sudo apt-get install libsndfile1 ffmpeg

# macOS:
brew install libsndfile ffmpeg

# Then reinstall Python packages
pip install --force-reinstall librosa soundfile
```

### Issue: Out of memory

**Solution:**
- Close other applications
- Use smaller audio files (< 10MB)
- Increase system swap space
- Use a machine with more RAM

### Issue: Slow response times

**Solution:**
- Use shorter audio clips (< 30 seconds)
- Upgrade to faster hardware
- See IMPROVEMENTS.md for optimization tips

## Python Code Example

```python
import requests
import base64

# Read audio file
with open('audio.mp3', 'rb') as f:
    audio_bytes = f.read()

# Encode to base64
audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')

# Make API request
response = requests.post(
    'http://localhost:8000/api/voice-detection',
    headers={
        'Content-Type': 'application/json',
        'x-api-key': 'sk_test_123456789'
    },
    json={
        'language': 'English',
        'audioFormat': 'mp3',
        'audioBase64': audio_base64
    }
)

# Print result
result = response.json()
print(f"Classification: {result['classification']}")
print(f"Confidence: {result['confidenceScore']}")
print(f"Explanation: {result['explanation']}")
```

## Next Steps

### 1. Test with Real Audio Files

Get sample audio files:
- Record your own voice
- Use text-to-speech tools for AI samples
- Download test files from the problem statement

### 2. Deploy to Production

See `DEPLOYMENT.md` for cloud deployment options.

### 3. Improve Accuracy

See `IMPROVEMENTS.md` for advanced detection techniques.

### 4. Customize

- Adjust detection thresholds in `voice_detector.py`
- Add logging
- Add rate limiting
- Customize error messages

## Useful Endpoints

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Root**: http://localhost:8000/

## Support Files

- `README.md` - Complete documentation
- `DEPLOYMENT.md` - Cloud deployment guide
- `IMPROVEMENTS.md` - Accuracy improvement guide
- `test_api.py` - Automated testing script
- `Dockerfile` - Container deployment
- `docker-compose.yml` - Docker compose setup

## Getting Help

If you're stuck:

1. Check the error message carefully
2. Review the Common Issues section above
3. Check API logs in the terminal
4. Test with the `/health` endpoint
5. Try the interactive docs at `/docs`

## Production Checklist

Before deploying to production:

- [ ] Change the default API key
- [ ] Test all 5 languages
- [ ] Add rate limiting
- [ ] Enable HTTPS
- [ ] Set up monitoring
- [ ] Add error tracking (Sentry)
- [ ] Configure CORS properly
- [ ] Set up backups
- [ ] Load test the API
- [ ] Review security settings

## Performance Tips

- Keep audio files under 10MB
- Use MP3 format (as specified)
- Audio length: 5-30 seconds works best
- Server RAM: 2GB minimum, 4GB recommended
- CPU: Multi-core recommended for concurrent requests

---

**You're all set! Your AI Voice Detection API is now running.** 🎉

Test it, deploy it, and start detecting AI-generated voices!
