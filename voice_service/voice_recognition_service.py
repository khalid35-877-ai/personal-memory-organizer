#!/usr/bin/env python3
"""
Voice Recognition Service for Personal Memory Organizer
A Python-based speech-to-text service with AI and database integration.
"""

import speech_recognition as sr
import json
import sys
import os
from datetime import datetime
import logging
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse

# Import our services
from config import config
from ai_service import ai_service
from database_service import db_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('voice_service.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class VoiceRecognitionService:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.is_listening = False
        self.last_result = ""

        # Configure recognizer settings
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8

        logger.info("Voice Recognition Service initialized")

    def list_microphones(self):
        """List available microphones"""
        try:
            microphones = sr.Microphone.list_microphone_names()
            return microphones
        except Exception as e:
            logger.error(f"Error listing microphones: {e}")
            return []

    def calibrate_microphone(self, microphone_index=None):
        """Calibrate microphone for ambient noise"""
        try:
            with sr.Microphone(device_index=microphone_index) as source:
                logger.info("Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                logger.info("Microphone calibrated")
                return True
        except Exception as e:
            logger.error(f"Error calibrating microphone: {e}")
            return False

    def listen_and_transcribe(self, microphone_index=None, timeout=10, language="en-US"):
        """
        Listen for speech and return transcription

        Args:
            microphone_index: Index of microphone to use (None for default)
            timeout: Maximum time to listen (seconds)
            language: Language code (e.g., "en-US", "es-ES")

        Returns:
            dict: Result with success status and transcription
        """
        if self.is_listening:
            return {"success": False, "error": "Already listening"}

        self.is_listening = True
        result = {"success": False, "transcription": "", "error": ""}

        try:
            with sr.Microphone(device_index=microphone_index) as source:
                logger.info(f"Listening with microphone {microphone_index}...")

                # Listen for audio
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=30)

                logger.info("Processing audio...")

                # Recognize speech using Google Speech Recognition
                transcription = self.recognizer.recognize_google(audio, language=language)

                result["success"] = True
                result["transcription"] = transcription
                self.last_result = transcription

                logger.info(f"Transcription successful: {transcription[:50]}...")

        except sr.WaitTimeoutError:
            result["error"] = "No speech detected within timeout period"
            logger.warning("Speech timeout")
        except sr.UnknownValueError:
            result["error"] = "Could not understand audio"
            logger.warning("Speech recognition failed - unknown value")
        except sr.RequestError as e:
            result["error"] = f"Could not request results from speech service: {e}"
            logger.error(f"Speech service request error: {e}")
        except Exception as e:
            result["error"] = f"Unexpected error: {str(e)}"
            logger.error(f"Unexpected error during speech recognition: {e}")
        finally:
            self.is_listening = False

        return result

    def get_status(self):
        """Get current service status"""
        return {
            "is_listening": self.is_listening,
            "last_result": self.last_result,
            "microphones": self.list_microphones()
        }

class VoiceRecognitionHandler(BaseHTTPRequestHandler):
    def __init__(self, voice_service, *args, **kwargs):
        self.voice_service = voice_service
        super().__init__(*args, **kwargs)

    def do_GET(self):
        """Handle GET requests"""
        try:
            if self.path == "/status":
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()

                status = self.voice_service.get_status()
                self.wfile.write(json.dumps(status).encode())

            elif self.path == "/microphones":
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()

                microphones = self.voice_service.list_microphones()
                self.wfile.write(json.dumps({"microphones": microphones}).encode())

            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b'Not Found')

        except Exception as e:
            logger.error(f"Error handling GET request: {e}")
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode())

    def do_POST(self):
        """Handle POST requests"""
        try:
            if self.path == "/listen":
                # Parse request body
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                params = json.loads(post_data.decode())

                microphone_index = params.get('microphone_index')
                timeout = params.get('timeout', 10)
                language = params.get('language', 'en-US')

                # Perform speech recognition
                result = self.voice_service.listen_and_transcribe(
                    microphone_index=microphone_index,
                    timeout=timeout,
                    language=language
                )

                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()

                self.wfile.write(json.dumps(result).encode())

            elif self.path == "/calibrate":
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                params = json.loads(post_data.decode())

                microphone_index = params.get('microphone_index')

                success = self.voice_service.calibrate_microphone(microphone_index)

                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()

                self.wfile.write(json.dumps({"success": success}).encode())

            elif self.path.startswith("/ai/"):
                self._handle_ai_requests()

            elif self.path.startswith("/db/"):
                self._handle_database_requests()

            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b'Not Found')

        except Exception as e:
            logger.error(f"Error handling POST request: {e}")
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode())

    def _handle_ai_requests(self):
        """Handle AI-related requests"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            params = json.loads(post_data.decode())

            if self.path == "/ai/summarize":
                title = params.get('title', '')
                content = params.get('content', '')
                summary = ai_service.summarize_memory(title, content)

                response = {
                    "success": summary is not None,
                    "summary": summary
                }

            elif self.path == "/ai/extract_keywords":
                text = params.get('text', '')
                keywords = ai_service.extract_keywords(text)

                response = {
                    "success": keywords is not None,
                    "keywords": keywords
                }

            elif self.path == "/ai/analyze_sentiment":
                text = params.get('text', '')
                sentiment = ai_service.analyze_sentiment(text)

                response = {
                    "success": sentiment is not None,
                    "sentiment": sentiment
                }

            elif self.path == "/ai/generate_insights":
                memories = params.get('memories', [])
                insights = ai_service.generate_memory_insights(memories)

                response = {
                    "success": insights is not None,
                    "insights": insights
                }

            elif self.path == "/ai/improve_writing":
                content = params.get('content', '')
                suggestions = ai_service.improve_memory_writing(content)

                response = {
                    "success": suggestions is not None,
                    "suggestions": suggestions
                }

            else:
                response = {"success": False, "error": "Unknown AI endpoint"}

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode())

        except Exception as e:
            logger.error(f"Error handling AI request: {e}")
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"success": False, "error": str(e)}).encode())

    def _handle_database_requests(self):
        """Handle database-related requests"""
        try:
            if self.path == "/db/connect":
                success = db_service.connect()
                if success:
                    db_service.create_tables()

                response = {"success": success}

            elif self.path == "/db/memories":
                if self.headers.get('Content-Type') == 'application/json':
                    # POST - insert memory
                    content_length = int(self.headers['Content-Length'])
                    post_data = self.rfile.read(content_length)
                    memory_data = json.loads(post_data.decode())

                    memory_id = db_service.insert_memory(memory_data)
                    response = {
                        "success": memory_id is not None,
                        "memory_id": memory_id
                    }
                else:
                    # GET - retrieve memories
                    limit = int(self.headers.get('X-Limit', 50))
                    offset = int(self.headers.get('X-Offset', 0))
                    search = self.headers.get('X-Search')
                    tags = self.headers.get('X-Tags')

                    if tags:
                        tags = tags.split(',')

                    memories = db_service.get_memories(
                        limit=limit,
                        offset=offset,
                        search_query=search,
                        tags=tags
                    )

                    response = {"success": True, "memories": memories}

            elif self.path.startswith("/db/memories/") and self.headers.get('Content-Type') == 'application/json':
                # PUT - update memory
                memory_id = int(self.path.split('/')[-1])
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                updates = json.loads(post_data.decode())

                success = db_service.update_memory(memory_id, updates)
                response = {"success": success}

            elif self.path.startswith("/db/memories/") and self.headers.get('X-Delete') == 'true':
                # DELETE - delete memory
                memory_id = int(self.path.split('/')[-1])
                success = db_service.delete_memory(memory_id)
                response = {"success": success}

            elif self.path.startswith("/db/insights/"):
                memory_id = int(self.path.split('/')[-1])

                if self.headers.get('Content-Type') == 'application/json':
                    # POST - add insight
                    content_length = int(self.headers['Content-Length'])
                    post_data = self.rfile.read(content_length)
                    insight_data = json.loads(post_data.decode())

                    insight_id = db_service.add_memory_insight(
                        memory_id,
                        insight_data.get('type', 'general'),
                        insight_data.get('content', '')
                    )

                    response = {
                        "success": insight_id is not None,
                        "insight_id": insight_id
                    }
                else:
                    # GET - get insights
                    insights = db_service.get_memory_insights(memory_id)
                    response = {"success": True, "insights": insights}

            else:
                response = {"success": False, "error": "Unknown database endpoint"}

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode())

        except Exception as e:
            logger.error(f"Error handling database request: {e}")
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"success": False, "error": str(e)}).encode())

    def log_message(self, format, *args):
        """Override to use our logger"""
        logger.info(f"HTTP {format % args}")

def run_server(port=8080):
    """Run the HTTP server"""
    voice_service = VoiceRecognitionService()

    # Create custom handler class with voice service instance
    def handler_class(*args, **kwargs):
        return VoiceRecognitionHandler(voice_service, *args, **kwargs)

    server_address = ('localhost', port)
    httpd = HTTPServer(server_address, handler_class)

    logger.info(f"Voice Recognition Service starting on port {port}")
    logger.info("Available endpoints:")
    logger.info("  GET  /status      - Get service status")
    logger.info("  GET  /microphones - List available microphones")
    logger.info("  POST /listen      - Start speech recognition")
    logger.info("  POST /calibrate   - Calibrate microphone")
    logger.info("  POST /ai/*        - AI processing endpoints")
    logger.info("  POST /db/*        - Database operations")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Server shutting down...")
        httpd.shutdown()

def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Voice Recognition Service')
    parser.add_argument('--port', type=int, default=8080, help='Port to run server on')
    parser.add_argument('--test', action='store_true', help='Run a quick test')

    args = parser.parse_args()

    if args.test:
        # Run a quick test
        logger.info("Running voice recognition test...")
        service = VoiceRecognitionService()

        print("Available microphones:")
        mics = service.list_microphones()
        for i, mic in enumerate(mics):
            print(f"  {i}: {mic}")

        print("\nTesting speech recognition (speak now)...")
        result = service.listen_and_transcribe(timeout=5)

        if result["success"]:
            print(f"✓ Success: {result['transcription']}")
        else:
            print(f"✗ Failed: {result['error']}")

    else:
        # Run the server
        run_server(args.port)

if __name__ == "__main__":
    main()