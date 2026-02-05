"""
AI Voice Detection API
Detects whether audio is AI-generated or human across 5 languages
"""

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, validator
import uvicorn
from typing import Literal
import logging

from voice_detector import VoiceDetector

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Voice Detection API",
    description="Detects AI-generated vs Human voices in multiple languages",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Key configuration
API_KEY = "sk_test_123456789"  # Replace with your secure API key

# Initialize voice detector
detector = VoiceDetector()

# Request/Response Models
class VoiceDetectionRequest(BaseModel):
    language: Literal["Tamil", "English", "Hindi", "Malayalam", "Telugu"]
    audioFormat: Literal["mp3"]
    audioBase64: str
    
    @validator('audioBase64')
    def validate_base64(cls, v):
        if not v or len(v) < 100:
            raise ValueError('Invalid or too short base64 audio data')
        return v

class VoiceDetectionResponse(BaseModel):
    status: str
    language: str
    classification: Literal["AI_GENERATED", "HUMAN"]
    confidenceScore: float
    explanation: str

class ErrorResponse(BaseModel):
    status: str
    message: str


# API Key validation dependency
async def verify_api_key(x_api_key: str = Header(None)):
    if x_api_key is None:
        raise HTTPException(
            status_code=401,
            detail="API key is missing"
        )
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=403,
            detail="Invalid API key"
        )
    return x_api_key


@app.get("/")
async def root():
    return {
        "message": "AI Voice Detection API",
        "version": "1.0.0",
        "endpoints": ["/api/voice-detection"]
    }


@app.post("/api/voice-detection", response_model=VoiceDetectionResponse)
async def detect_voice(
    request: VoiceDetectionRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Detect whether a voice sample is AI-generated or human
    
    Args:
        request: VoiceDetectionRequest containing language, format, and base64 audio
        api_key: API key for authentication (from header)
    
    Returns:
        VoiceDetectionResponse with classification and confidence score
    """
    try:
        logger.info(f"Processing voice detection for language: {request.language}")
        
        # Perform voice detection
        result = detector.detect(
            audio_base64=request.audioBase64,
            language=request.language
        )
        
        logger.info(f"Detection complete: {result['classification']} (confidence: {result['confidenceScore']})")
        
        return VoiceDetectionResponse(
            status="success",
            language=request.language,
            classification=result["classification"],
            confidenceScore=result["confidenceScore"],
            explanation=result["explanation"]
        )
        
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Processing error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": detector.is_ready()
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
