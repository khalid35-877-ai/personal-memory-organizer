#!/usr/bin/env python3
"""
Voice Service Client
Simple client to test the voice recognition service
"""

import requests
import json
import time

class VoiceServiceClient:
    def __init__(self, host='localhost', port=3000):
        self.base_url = f'http://{host}:{port}'

    def get_status(self):
        """Get service status"""
        try:
            response = requests.get(f'{self.base_url}/status')
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def list_microphones(self):
        """List available microphones"""
        try:
            response = requests.get(f'{self.base_url}/microphones')
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def calibrate_microphone(self, microphone_index=None):
        """Calibrate microphone"""
        try:
            data = {}
            if microphone_index is not None:
                data['microphone_index'] = microphone_index

            response = requests.post(
                f'{self.base_url}/calibrate',
                json=data,
                headers={'Content-Type': 'application/json'}
            )
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def listen_and_transcribe(self, microphone_index=None, timeout=10, language="en-US"):
        """Start speech recognition"""
        try:
            data = {
                'timeout': timeout,
                'language': language
            }
            if microphone_index is not None:
                data['microphone_index'] = microphone_index

            response = requests.post(
                f'{self.base_url}/listen',
                json=data,
                headers={'Content-Type': 'application/json'}
            )
            return response.json()
        except Exception as e:
            return {"error": str(e)}

def main():
    """Test the voice service"""
    client = VoiceServiceClient()

    print("Testing Voice Recognition Service Client")
    print("=" * 50)

    # Check status
    print("1. Checking service status...")
    status = client.get_status()
    if "error" in status:
        print(f"   ✗ Service not running: {status['error']}")
        print("   Make sure to start the voice service first:")
        print("   python voice_recognition_service.py")
        return
    else:
        print(f"   ✓ Service running: {status}")

    # List microphones
    print("\n2. Listing available microphones...")
    mics = client.list_microphones()
    if "error" in mics:
        print(f"   ✗ Error: {mics['error']}")
    else:
        microphones = mics.get('microphones', [])
        if microphones:
            print(f"   ✓ Found {len(microphones)} microphones:")
            for i, mic in enumerate(microphones):
                print(f"     {i}: {mic}")
        else:
            print("   ✗ No microphones found")

    # Calibrate microphone
    print("\n3. Calibrating microphone...")
    calib = client.calibrate_microphone()
    if calib.get('success'):
        print("   ✓ Microphone calibrated")
    else:
        print("   ✗ Calibration failed")

    # Test speech recognition
    print("\n4. Testing speech recognition...")
    print("   Speak now (5 second timeout)...")
    result = client.listen_and_transcribe(timeout=5)

    if result.get('success'):
        transcription = result.get('transcription', '')
        print(f"   ✓ Success: '{transcription}'")
    else:
        error = result.get('error', 'Unknown error')
        print(f"   ✗ Failed: {error}")

    print("\nTest completed!")

if __name__ == "__main__":
    main()