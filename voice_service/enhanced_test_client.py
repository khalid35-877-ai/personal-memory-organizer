#!/usr/bin/env python3
"""
Enhanced Voice Service Test Client
Tests voice recognition, AI processing, and database operations
"""

import requests
import json
import time

class EnhancedVoiceServiceClient:
    def __init__(self, host='localhost', port=3000):
        self.base_url = f'http://{host}:{port}'

    def test_voice_service(self):
        """Test basic voice service functionality"""
        print("=== Testing Voice Service ===")

        # Check status
        print("1. Checking service status...")
        status = self._get("/status")
        if status and "error" not in status:
            print(f"   ✓ Service running: {status.get('is_listening', 'unknown')}")

            microphones = status.get('microphones', [])
            print(f"   ✓ Found {len(microphones)} microphones")
        else:
            print("   ✗ Service not running")
            return False

        # Calibrate microphone
        print("\n2. Calibrating microphone...")
        result = self._post("/calibrate", {})
        if result and result.get('success'):
            print("   ✓ Microphone calibrated")
        else:
            print("   ✗ Calibration failed")

        return True

    def test_ai_service(self):
        """Test AI processing functionality"""
        print("\n=== Testing AI Service ===")

        # Test summarization
        print("1. Testing memory summarization...")
        summary_data = {
            "title": "My First Day at College",
            "content": "Today was my first day at college. I woke up early and felt nervous but excited. The campus is beautiful with lots of green spaces and modern buildings. I met my roommate who seems really nice. Classes were interesting but challenging. I made some new friends in the cafeteria. Overall, it was a great start to my college journey."
        }
        result = self._post("/ai/summarize", summary_data)
        if result and result.get('success'):
            print(f"   ✓ Summary: {result.get('summary', '')[:100]}...")
        else:
            print("   ✗ Summarization failed")

        # Test keyword extraction
        print("\n2. Testing keyword extraction...")
        keyword_data = {
            "text": "I went hiking in the mountains with my friends. We saw beautiful waterfalls and wildlife. The weather was perfect and we had a picnic lunch."
        }
        result = self._post("/ai/extract_keywords", keyword_data)
        if result and result.get('success'):
            print(f"   ✓ Keywords: {result.get('keywords', '')}")
        else:
            print("   ✗ Keyword extraction failed")

        # Test sentiment analysis
        print("\n3. Testing sentiment analysis...")
        sentiment_data = {
            "text": "This was the most amazing vacation I've ever had!"
        }
        result = self._post("/ai/analyze_sentiment", sentiment_data)
        if result and result.get('success'):
            print(f"   ✓ Sentiment: {result.get('sentiment', '')}")
        else:
            print("   ✗ Sentiment analysis failed")

    def test_database_service(self):
        """Test database functionality"""
        print("\n=== Testing Database Service ===")

        # Connect to database
        print("1. Connecting to database...")
        result = self._post("/db/connect", {})
        if result and result.get('success'):
            print("   ✓ Database connected")
        else:
            print("   ✗ Database connection failed")
            return

        # Insert a test memory
        print("\n2. Inserting test memory...")
        memory_data = {
            "title": "Test Memory",
            "content": "This is a test memory created by the test client.",
            "source": "test",
            "is_important": False,
            "tags": ["test", "automation"]
        }
        result = self._post("/db/memories", memory_data)
        if result and result.get('success'):
            memory_id = result.get('memory_id')
            print(f"   ✓ Memory inserted with ID: {memory_id}")

            # Retrieve memories
            print("\n3. Retrieving memories...")
            memories = self._get("/db/memories")
            if memories and memories.get('success'):
                mem_list = memories.get('memories', [])
                print(f"   ✓ Retrieved {len(mem_list)} memories")

                # Add AI insight
                if memory_id:
                    print("\n4. Adding AI insight...")
                    insight_data = {
                        "type": "summary",
                        "content": "This is a test memory for automated testing."
                    }
                    result = self._post(f"/db/insights/{memory_id}", insight_data)
                    if result and result.get('success'):
                        print("   ✓ AI insight added")
                    else:
                        print("   ✗ Failed to add insight")
            else:
                print("   ✗ Failed to retrieve memories")
        else:
            print("   ✗ Failed to insert memory")

    def _get(self, endpoint):
        """Make GET request"""
        try:
            response = requests.get(f'{self.base_url}{endpoint}', timeout=10)
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            print(f"GET request failed: {e}")
            return None

    def _post(self, endpoint, data):
        """Make POST request"""
        try:
            response = requests.post(
                f'{self.base_url}{endpoint}',
                json=data,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            print(f"POST request failed: {e}")
            return None

def main():
    """Run all tests"""
    client = EnhancedVoiceServiceClient()

    print("Enhanced Voice Service Test Client")
    print("=" * 50)

    # Test basic voice service
    if not client.test_voice_service():
        print("\n❌ Voice service tests failed. Make sure the service is running.")
        return

    # Test AI service
    client.test_ai_service()

    # Test database service
    client.test_database_service()

    print("\n" + "=" * 50)
    print("✅ All tests completed!")

if __name__ == "__main__":
    main()