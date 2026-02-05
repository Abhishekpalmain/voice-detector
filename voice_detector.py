"""
Voice Detector Module
Handles audio processing and AI vs Human classification
"""

import base64
import io
import numpy as np
import librosa
import torch
from typing import Dict, Tuple
import logging
from pathlib import Path
import tempfile

logger = logging.getLogger(__name__)


class VoiceDetector:
    """
    AI Voice Detection System
    Uses audio feature analysis and machine learning to detect AI-generated voices
    """
    
    def __init__(self):
        """Initialize the voice detector"""
        self.sample_rate = 16000  # Standard sample rate for speech
        self.model_ready = False
        self._load_model()
    
    def _load_model(self):
        """Load or initialize the detection model"""
        try:
            # For now, we'll use a feature-based approach
            # In production, you'd load a pre-trained model here
            logger.info("Initializing voice detection model...")
            
            # Placeholder for model loading
            # self.model = torch.load('model.pth')
            # self.model.eval()
            
            self.model_ready = True
            logger.info("Voice detection model ready")
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            self.model_ready = False
    
    def is_ready(self) -> bool:
        """Check if the detector is ready"""
        return self.model_ready
    
    def detect(self, audio_base64: str, language: str) -> Dict:
        """
        Main detection method
        
        Args:
            audio_base64: Base64 encoded MP3 audio
            language: Language of the audio
        
        Returns:
            Dictionary with classification, confidence, and explanation
        """
        # Decode base64 and load audio
        audio_data, sr = self._decode_audio(audio_base64)
        
        # Extract features
        features = self._extract_features(audio_data, sr)
        
        # Perform classification
        classification, confidence = self._classify(features, language)
        
        # Generate explanation
        explanation = self._generate_explanation(features, classification, confidence)
        
        return {
            "classification": classification,
            "confidenceScore": round(confidence, 2),
            "explanation": explanation
        }
    
    def _decode_audio(self, audio_base64: str) -> Tuple[np.ndarray, int]:
        """
        Decode base64 audio to numpy array
        
        Args:
            audio_base64: Base64 encoded audio
        
        Returns:
            Tuple of (audio_data, sample_rate)
        """
        try:
            # Decode base64
            audio_bytes = base64.b64decode(audio_base64)
            
            # Create temporary file for librosa to read
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp_file:
                tmp_file.write(audio_bytes)
                tmp_path = tmp_file.name
            
            # Load audio with librosa
            audio_data, sr = librosa.load(tmp_path, sr=self.sample_rate)
            
            # Clean up temp file
            Path(tmp_path).unlink()
            
            logger.info(f"Audio loaded: {len(audio_data)} samples at {sr} Hz")
            return audio_data, sr
            
        except Exception as e:
            logger.error(f"Error decoding audio: {str(e)}")
            raise ValueError(f"Failed to decode audio: {str(e)}")
    
    def _extract_features(self, audio_data: np.ndarray, sr: int) -> Dict:
        """
        Extract audio features for detection
        
        Args:
            audio_data: Audio signal as numpy array
            sr: Sample rate
        
        Returns:
            Dictionary of extracted features
        """
        features = {}
        
        try:
            # 1. Spectral features
            spectral_centroids = librosa.feature.spectral_centroid(y=audio_data, sr=sr)[0]
            features['spectral_centroid_mean'] = np.mean(spectral_centroids)
            features['spectral_centroid_std'] = np.std(spectral_centroids)
            
            # 2. Zero crossing rate (indicates voice naturalness)
            zcr = librosa.feature.zero_crossing_rate(audio_data)[0]
            features['zcr_mean'] = np.mean(zcr)
            features['zcr_std'] = np.std(zcr)
            
            # 3. MFCC (Mel-frequency cepstral coefficients)
            mfccs = librosa.feature.mfcc(y=audio_data, sr=sr, n_mfcc=13)
            features['mfcc_mean'] = np.mean(mfccs, axis=1)
            features['mfcc_std'] = np.std(mfccs, axis=1)
            
            # 4. Spectral rolloff
            rolloff = librosa.feature.spectral_rolloff(y=audio_data, sr=sr)[0]
            features['rolloff_mean'] = np.mean(rolloff)
            
            # 5. Chroma features
            chroma = librosa.feature.chroma_stft(y=audio_data, sr=sr)
            features['chroma_mean'] = np.mean(chroma)
            features['chroma_std'] = np.std(chroma)
            
            # 6. RMS Energy
            rms = librosa.feature.rms(y=audio_data)[0]
            features['rms_mean'] = np.mean(rms)
            features['rms_std'] = np.std(rms)
            
            # 7. Pitch consistency (AI voices often have very consistent pitch)
            pitches, magnitudes = librosa.piptrack(y=audio_data, sr=sr)
            pitch_values = []
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:
                    pitch_values.append(pitch)
            
            if pitch_values:
                features['pitch_mean'] = np.mean(pitch_values)
                features['pitch_std'] = np.std(pitch_values)
                features['pitch_variation'] = np.std(pitch_values) / (np.mean(pitch_values) + 1e-6)
            else:
                features['pitch_mean'] = 0
                features['pitch_std'] = 0
                features['pitch_variation'] = 0
            
            logger.info(f"Extracted {len(features)} feature groups")
            return features
            
        except Exception as e:
            logger.error(f"Error extracting features: {str(e)}")
            raise ValueError(f"Feature extraction failed: {str(e)}")
    
    def _classify(self, features: Dict, language: str) -> Tuple[str, float]:
        """
        Classify audio as AI-generated or human
        
        Args:
            features: Extracted audio features
            language: Language of the audio
        
        Returns:
            Tuple of (classification, confidence_score)
        """
        # This is a simplified heuristic-based classifier
        # In production, replace this with a trained ML model
        
        ai_indicators = 0
        total_checks = 0
        
        # Check 1: Pitch variation (AI voices often have very consistent pitch)
        total_checks += 1
        if features.get('pitch_variation', 1.0) < 0.15:
            ai_indicators += 1
        
        # Check 2: Zero crossing rate consistency
        total_checks += 1
        if features.get('zcr_std', 1.0) < 0.02:
            ai_indicators += 1
        
        # Check 3: Spectral centroid consistency
        total_checks += 1
        if features.get('spectral_centroid_std', 1000) < 500:
            ai_indicators += 1
        
        # Check 4: RMS energy consistency (AI voices often have very consistent energy)
        total_checks += 1
        if features.get('rms_std', 1.0) < 0.01:
            ai_indicators += 1
        
        # Check 5: MFCC variation
        total_checks += 1
        mfcc_std = features.get('mfcc_std', np.zeros(13))
        if isinstance(mfcc_std, np.ndarray) and np.mean(mfcc_std) < 5.0:
            ai_indicators += 1
        
        # Calculate confidence
        ai_probability = ai_indicators / total_checks
        
        # Determine classification
        if ai_probability >= 0.5:
            classification = "AI_GENERATED"
            confidence = 0.6 + (ai_probability - 0.5) * 0.8  # Scale to 0.6-1.0
        else:
            classification = "HUMAN"
            confidence = 0.6 + (0.5 - ai_probability) * 0.8  # Scale to 0.6-1.0
        
        logger.info(f"Classification: {classification} with {ai_indicators}/{total_checks} AI indicators")
        
        return classification, confidence
    
    def _generate_explanation(self, features: Dict, classification: str, confidence: float) -> str:
        """
        Generate human-readable explanation for the classification
        
        Args:
            features: Extracted features
            classification: AI_GENERATED or HUMAN
            confidence: Confidence score
        
        Returns:
            Explanation string
        """
        explanations = []
        
        if classification == "AI_GENERATED":
            # Check various indicators
            if features.get('pitch_variation', 1.0) < 0.15:
                explanations.append("unnatural pitch consistency")
            
            if features.get('zcr_std', 1.0) < 0.02:
                explanations.append("robotic speech patterns")
            
            if features.get('spectral_centroid_std', 1000) < 500:
                explanations.append("synthetic spectral characteristics")
            
            if features.get('rms_std', 1.0) < 0.01:
                explanations.append("uniform energy distribution")
            
            if not explanations:
                explanations.append("artificial voice characteristics detected")
            
            explanation = f"Detected {', '.join(explanations)}"
        
        else:  # HUMAN
            if features.get('pitch_variation', 0) > 0.2:
                explanations.append("natural pitch variation")
            
            if features.get('zcr_std', 0) > 0.03:
                explanations.append("organic speech patterns")
            
            if features.get('spectral_centroid_std', 0) > 600:
                explanations.append("natural spectral dynamics")
            
            if not explanations:
                explanations.append("natural human voice characteristics")
            
            explanation = f"Identified {', '.join(explanations)}"
        
        return explanation
