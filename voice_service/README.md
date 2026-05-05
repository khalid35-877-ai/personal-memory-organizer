# Voice Recognition Service

A Python-based speech-to-text service for the Personal Memory Organizer Flutter app.

## Overview

This service provides reliable speech recognition capabilities using Python's `speech_recognition` library, which works with multiple speech recognition engines including Google Speech Recognition, Sphinx, and others.

## Features

- **Speech Recognition**: Real-time voice-to-text using Google Speech API
- **AI Processing**: Memory summarization, keyword extraction, sentiment analysis
- **Database Integration**: PostgreSQL support with advanced queries
- **Multi-Microphone Support**: Automatic device detection and selection
- **RESTful API**: Clean HTTP endpoints for all functionality
- **Cross-Platform**: Works on Windows, macOS, and Linux

## Installation

1. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install PyAudio** (system audio library):
   - **Windows**: `pip install pyaudio`
   - **macOS**: `brew install portaudio && pip install pyaudio`
   - **Linux**: `sudo apt-get install python3-pyaudio`

## Installation & Setup

### Prerequisites
- Python 3.11+
- PostgreSQL (optional, for advanced database features)
- Git

### 1. Install Dependencies
```bash
# Install Python packages (includes AI and database libraries)
pip install -r requirements.txt

# Install PyAudio for speech recognition
pip install pyaudio
```

### 2. Environment Configuration
Create a `.env` file in the project root with your credentials:

```bash
# Copy the example file
cp ../.env.example ../.env

# Edit with your actual credentials:
# GROQ_API_KEY=your_groq_api_key_here
# POSTGRES_PASSWORD=your_postgres_password_here
```

## Usage

### Starting the Service

```bash
# Start the HTTP server (default port 8080)
python voice_recognition_service.py

# Start on a different port
python voice_recognition_service.py --port 3000

# Run a quick test
python voice_recognition_service.py --test
```

### Testing the Service

```bash
# Run the test client
python test_client.py
```

## API Endpoints

### GET /status
Get current service status and available microphones.

**Response:**
```json
{
  "is_listening": false,
  "last_result": "Hello world",
  "microphones": ["Microphone 1", "Microphone 2"]
}
```

### GET /microphones
List all available microphones.

**Response:**
```json
{
  "microphones": ["Microphone 1", "Microphone 2", "Built-in Microphone"]
}
```

### POST /calibrate
Calibrate microphone for ambient noise.

**Request:**
```json
{
  "microphone_index": 0
}
```

**Response:**
```json
{
  "success": true
}
```

### POST /listen
Start speech recognition and return transcription.

**Request:**
```json
{
  "microphone_index": 0,
  "timeout": 10,
  "language": "en-US"
}
```

**Response (Success):**
```json
{
  "success": true,
  "transcription": "Hello, this is a test transcription."
}
```

### POST /ai/summarize
Generate a concise summary of a memory.

**Request:**
```json
{
  "title": "My Vacation",
  "content": "Long detailed content about the vacation..."
}
```

**Response:**
```json
{
  "success": true,
  "summary": "A brief 2-3 sentence summary of the memory."
}
```

### POST /ai/extract_keywords
Extract key topics and tags from text.

**Request:**
```json
{
  "text": "Content to analyze for keywords..."
}
```

**Response:**
```json
{
  "success": true,
  "keywords": "keyword1, keyword2, keyword3"
}
```

### POST /ai/analyze_sentiment
Analyze the sentiment of text.

**Request:**
```json
{
  "text": "Text to analyze for sentiment..."
}
```

**Response:**
```json
{
  "success": true,
  "sentiment": "POSITIVE"
}
```

### POST /ai/generate_insights
Generate insights from multiple memories.

**Request:**
```json
{
  "memories": [
    {"title": "Memory 1", "content": "Content..."},
    {"title": "Memory 2", "content": "Content..."}
  ]
}
```

### POST /ai/improve_writing
Suggest improvements for memory writing.

**Request:**
```json
{
  "content": "Memory content to improve..."
}
```

## Database Endpoints

### POST /db/connect
Connect to and initialize the PostgreSQL database.

**Response:**
```json
{
  "success": true
}
```

### GET /db/memories
Retrieve memories with optional filtering.

**Headers:**
- `X-Limit`: Number of results (default: 50)
- `X-Offset`: Pagination offset (default: 0)
- `X-Search`: Search query for full-text search
- `X-Tags`: Comma-separated list of tags to filter by

### POST /db/memories
Insert a new memory.

**Request:**
```json
{
  "title": "Memory Title",
  "content": "Memory content...",
  "source": "manual",
  "is_important": false,
  "tags": ["tag1", "tag2"],
  "attachments": ["/path/to/file.jpg"]
}
```

### PUT /db/memories/{id}
Update an existing memory.

**Request:**
```json
{
  "title": "Updated Title",
  "content": "Updated content..."
}
```

### DELETE /db/memories/{id}
Delete a memory (use X-Delete header).

**Headers:**
- `X-Delete`: true

### GET /db/insights/{memory_id}
Get AI insights for a specific memory.

### POST /db/insights/{memory_id}
Add an AI insight to a memory.

**Request:**
```json
{
  "type": "summary",
  "content": "AI-generated insight content..."
}
```

## Integration with Flutter App

The Flutter app can communicate with this service using HTTP requests:

```dart
import 'package:http/http.dart' as http;
import 'dart:convert';

// Example: Start speech recognition
Future<String?> recognizeSpeech() async {
  try {
    final response = await http.post(
      Uri.parse('http://localhost:8080/listen'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'timeout': 10,
        'language': 'en-US'
      }),
    );

    if (response.statusCode == 200) {
      final result = jsonDecode(response.body);
      if (result['success']) {
        return result['transcription'];
      }
    }
  } catch (e) {
    print('Error: $e');
  }
  return null;
}
```

## Configuration

### Speech Recognition Settings

The service uses the following default settings (configurable in code):

- `energy_threshold`: 300 (minimum audio energy to consider for recording)
- `pause_threshold`: 0.8 seconds (how long to wait before considering speech complete)
- `timeout`: 10 seconds (maximum time to wait for speech to start)

### Supported Languages

The service supports any language code supported by Google Speech Recognition:

- `en-US` (English - US)
- `en-GB` (English - UK)
- `es-ES` (Spanish - Spain)
- `fr-FR` (French - France)
- `de-DE` (German - Germany)
- And many more...

## Troubleshooting

### Common Issues

1. **"No module named 'speech_recognition'"**
   - Install dependencies: `pip install -r requirements.txt`

2. **"Could not import PyAudio"**
   - Install PyAudio system library (see Installation section)

3. **"No microphones found"**
   - Check microphone permissions
   - Try different microphone index
   - Test with system audio settings

4. **Poor recognition quality**
   - Calibrate microphone with `/calibrate` endpoint
   - Reduce background noise
   - Try different microphone
   - Adjust energy_threshold in code

5. **Connection refused**
   - Make sure the service is running
   - Check the port number
   - Verify firewall settings

### Logs

Check `voice_service.log` for detailed error information and debugging.

## Architecture

```
Flutter App (Mobile)
    ↓ HTTP Requests
Voice Service (Python)
    ↓ speech_recognition library
Google Speech Recognition API
    ↓ Audio Processing
Microphone Input
```

## Security Considerations

- The service runs on localhost only by default
- No authentication implemented (add if exposing to network)
- Consider HTTPS for production deployments
- Audio data is processed locally when possible

## Future Enhancements

- [ ] WebSocket support for real-time streaming
- [ ] Offline speech recognition with Sphinx
- [ ] Audio file processing
- [ ] Multiple language simultaneous recognition
- [ ] Voice activity detection
- [ ] Custom wake words