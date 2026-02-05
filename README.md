# AI Voice Detection API

This API detects whether a voice recording is AI-generated or human across 5 languages: Tamil, English, Hindi, Malayalam, and Telugu.

## Features

- ✅ Multi-language support (Tamil, English, Hindi, Malayalam, Telugu)
- ✅ Base64 MP3 audio input
- ✅ API key authentication
- ✅ Confidence scoring
- ✅ Detailed explanations
- ✅ RESTful JSON API

## Setup Instructions

### 1. Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 2. Configuration

Edit `main.py` and change the API key:

```python
API_KEY = "your-secret-api-key-here"
```

### 3. Run the Server

```bash
python main.py
```

The API will start on `http://localhost:8000`

## API Usage

### Endpoint

```
POST http://localhost:8000/api/voice-detection
```

### Headers

```
Content-Type: application/json
x-api-key: sk_test_123456789
```

### Request Body

```json
{
  "language": "Tamil",
  "audioFormat": "mp3",
  "audioBase64": "SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjU2LjM2LjEwMAAAAAAA..."
}
```

### Response (Success)

```json
{
  "status": "success",
  "language": "Tamil",
  "classification": "AI_GENERATED",
  "confidenceScore": 0.91,
  "explanation": "Detected unnatural pitch consistency, robotic speech patterns"
}
```

### Response (Error)

```json
{
  "status": "error",
  "message": "Invalid API key or malformed request"
}
```

## Testing with cURL

```bash
# First, convert your MP3 to base64
base64 -i audio.mp3 -o audio_base64.txt

# Then make the request
curl -X POST http://localhost:8000/api/voice-detection \
  -H "Content-Type: application/json" \
  -H "x-api-key: sk_test_123456789" \
  -d '{
    "language": "English",
    "audioFormat": "mp3",
    "audioBase64": "'"$(cat audio_base64.txt)"'"
  }'
```

## Testing with Python

```python
import requests
import base64

# Read and encode audio file
with open('audio.mp3', 'rb') as f:
    audio_base64 = base64.b64encode(f.read()).decode('utf-8')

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

print(response.json())
```

## How It Works

### Audio Processing Pipeline

1. **Base64 Decoding**: Converts base64 string to MP3 binary
2. **Audio Loading**: Uses librosa to load and normalize audio
3. **Feature Extraction**: Extracts multiple audio features:
   - Spectral centroid (frequency content)
   - Zero crossing rate (voice naturalness)
   - MFCCs (voice characteristics)
   - Pitch variation (naturalness indicator)
   - RMS energy (volume consistency)
   - Chroma features (harmonic content)

4. **Classification**: Analyzes features to detect AI patterns:
   - Unnatural pitch consistency
   - Robotic speech patterns
   - Synthetic spectral characteristics
   - Uniform energy distribution

5. **Explanation Generation**: Creates human-readable explanation

### Detection Indicators

**AI-Generated Voice Indicators:**
- Very consistent pitch (low variation)
- Robotic/mechanical speech patterns
- Synthetic spectral characteristics
- Uniform energy levels
- Limited natural variation

**Human Voice Indicators:**
- Natural pitch variation
- Organic speech patterns
- Natural spectral dynamics
- Variable energy levels
- Natural breathing and pauses

## Deployment

### Docker Deployment

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t voice-detection-api .
docker run -p 8000:8000 voice-detection-api
```

### Cloud Deployment Options

1. **AWS EC2**: Deploy on a t2.medium or larger instance
2. **DigitalOcean**: Use App Platform or Droplet
3. **Heroku**: Deploy with Procfile
4. **Railway**: Simple deployment with GitHub integration

## Improving Accuracy

The current implementation uses feature-based heuristics. To improve accuracy:

1. **Use Pre-trained Models**: Integrate models from HuggingFace
   - wav2vec2 fine-tuned for deepfake detection
   - ASVspoof models

2. **Train Custom Model**: Collect dataset and train CNN on spectrograms

3. **Ensemble Approach**: Combine multiple detection methods

4. **Language-Specific Models**: Train separate models for each language

## API Endpoints

- `GET /` - API information
- `POST /api/voice-detection` - Main detection endpoint
- `GET /health` - Health check

## Security

- API key authentication required
- CORS enabled (configure for production)
- Input validation on all requests
- Error handling without exposing internals

## License

MIT License

## Support

For issues or questions, please contact support or file an issue.
