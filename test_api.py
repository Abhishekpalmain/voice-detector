"""
Test script for AI Voice Detection API
"""

import requests
import base64
import json
from pathlib import Path


def test_api_with_sample():
    """
    Test the API with a sample audio file
    """
    
    # API configuration
    API_URL = "http://localhost:8000/api/voice-detection"
    API_KEY = "sk_test_123456789"
    
    print("=" * 60)
    print("AI Voice Detection API - Test Script")
    print("=" * 60)
    
    # Test 1: Check if server is running
    print("\n[Test 1] Checking API health...")
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        print(f"✓ API is running: {response.json()}")
    except requests.exceptions.RequestException as e:
        print(f"✗ API is not accessible: {e}")
        print("\nMake sure to start the server first:")
        print("  python main.py")
        return
    
    # Test 2: Invalid API key
    print("\n[Test 2] Testing invalid API key...")
    try:
        response = requests.post(
            API_URL,
            headers={
                'Content-Type': 'application/json',
                'x-api-key': 'invalid_key'
            },
            json={
                'language': 'English',
                'audioFormat': 'mp3',
                'audioBase64': 'dGVzdA=='
            }
        )
        if response.status_code == 403:
            print("✓ API key validation working correctly")
        else:
            print(f"✗ Unexpected response: {response.status_code}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 3: Missing API key
    print("\n[Test 3] Testing missing API key...")
    try:
        response = requests.post(
            API_URL,
            headers={'Content-Type': 'application/json'},
            json={
                'language': 'English',
                'audioFormat': 'mp3',
                'audioBase64': 'dGVzdA=='
            }
        )
        if response.status_code == 401:
            print("✓ Missing API key handled correctly")
        else:
            print(f"✗ Unexpected response: {response.status_code}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 4: Invalid language
    print("\n[Test 4] Testing invalid language...")
    try:
        response = requests.post(
            API_URL,
            headers={
                'Content-Type': 'application/json',
                'x-api-key': API_KEY
            },
            json={
                'language': 'French',  # Not supported
                'audioFormat': 'mp3',
                'audioBase64': 'dGVzdA=='
            }
        )
        if response.status_code == 422:
            print("✓ Language validation working correctly")
        else:
            print(f"✗ Unexpected response: {response.status_code}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 5: Test with actual audio file (if exists)
    print("\n[Test 5] Testing with audio file...")
    
    # Check if sample audio exists
    sample_files = list(Path('.').glob('*.mp3'))
    
    if sample_files:
        audio_file = sample_files[0]
        print(f"Found audio file: {audio_file}")
        
        # Read and encode audio
        with open(audio_file, 'rb') as f:
            audio_base64 = base64.b64encode(f.read()).decode('utf-8')
        
        # Make request
        response = requests.post(
            API_URL,
            headers={
                'Content-Type': 'application/json',
                'x-api-key': API_KEY
            },
            json={
                'language': 'English',
                'audioFormat': 'mp3',
                'audioBase64': audio_base64
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✓ Detection successful!")
            print(f"\nResults:")
            print(f"  Language: {result['language']}")
            print(f"  Classification: {result['classification']}")
            print(f"  Confidence: {result['confidenceScore']}")
            print(f"  Explanation: {result['explanation']}")
        else:
            print(f"✗ Error: {response.status_code}")
            print(response.text)
    else:
        print("⚠ No MP3 files found in current directory")
        print("  Add an MP3 file to test with actual audio")
    
    # Test 6: Test all supported languages
    print("\n[Test 6] Testing all supported languages...")
    languages = ["Tamil", "English", "Hindi", "Malayalam", "Telugu"]
    
    # Create a minimal base64 MP3 (this won't work for real detection, just for API testing)
    # For real testing, you'd need actual audio files
    dummy_base64 = "SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjU2LjM2LjEwMAAAAAAA"
    
    for lang in languages:
        try:
            response = requests.post(
                API_URL,
                headers={
                    'Content-Type': 'application/json',
                    'x-api-key': API_KEY
                },
                json={
                    'language': lang,
                    'audioFormat': 'mp3',
                    'audioBase64': dummy_base64
                },
                timeout=30
            )
            
            # Note: This will likely fail with actual processing
            # but it tests the API accepts all languages
            print(f"  {lang}: Response code {response.status_code}")
            
        except Exception as e:
            print(f"  {lang}: Error - {e}")
    
    print("\n" + "=" * 60)
    print("Testing complete!")
    print("=" * 60)


def create_sample_request():
    """
    Create a sample cURL command for testing
    """
    print("\nSample cURL command:")
    print("-" * 60)
    
    curl_command = '''curl -X POST http://localhost:8000/api/voice-detection \\
  -H "Content-Type: application/json" \\
  -H "x-api-key: sk_test_123456789" \\
  -d '{
    "language": "English",
    "audioFormat": "mp3",
    "audioBase64": "YOUR_BASE64_ENCODED_AUDIO_HERE"
  }'
'''
    print(curl_command)
    print("-" * 60)


if __name__ == "__main__":
    test_api_with_sample()
    create_sample_request()
    
    print("\n📝 Next Steps:")
    print("1. Start the API server: python main.py")
    print("2. Add an MP3 file to this directory for testing")
    print("3. Run this test script: python test_api.py")
    print("4. Check the API documentation: http://localhost:8000/docs")
