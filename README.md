# Memora

A comprehensive Flutter mobile app for capturing, organizing, and managing personal memories with advanced features like voice input, media attachments, smart reminders, and AI-driven memory insights.

## 🎯 Project Overview

This app implements a three-phase development approach:

### Phase 1: Foundation (✅ Complete)
- **Offline MVP**: Full offline functionality with local SQLite database
- **Core Features**: Create, read, update, delete memories
- **Data Model**: Structured memory entries with tags, importance flags, and timestamps
- **UI/UX**: Clean, intuitive interface with search and filtering

### Phase 2: Voice Input & Media Support (✅ Complete)
- **Voice Recognition**: Python-based speech-to-text service with HTTP API
- **AI Processing**: Memory summarization, keyword extraction, sentiment analysis using Groq LLM
- **Database Integration**: PostgreSQL support with advanced queries and AI insights
- **Media Attachments**: Camera and gallery image support
- **Cross-Platform**: Flutter + Python architecture for reliable voice processing

### Phase 3: Reminder System (🔄 Next)
- **Smart Reminders**: Time-based notifications for important memories
- **Recurring Reminders**: Configurable reminder schedules
- **Background Processing**: Persistent notification system

## 🏗️ Architecture

```
├── Flutter App (Mobile)
│   ├── UI Layer (Screens)
│   ├── Business Logic (Repositories)
│   ├── Data Layer (SQLite)
│   └── Services (Media, Voice)
│
├── Python Voice Service (HTTP API)
│   ├── Speech Recognition
│   ├── Audio Processing
│   └── REST Endpoints
│
└── Local Storage
    ├── SQLite Database
    └── Media Files
```

## � Project Layout

```
personal_memory_organizer/
├── lib/
│   ├── main.dart
│   ├── models/
│   ├── repositories/
│   ├── screens/
│   ├── services/
│   └── widgets/
├── assets/
│   └── images/
├── android/
├── ios/
└── test/
```

- `lib/widgets/`: reusable brand and UI components such as `LogoHeader`
- `lib/screens/`: app flow screens including splash, list, detail, and add memory screens
- `assets/images/`: app logo and future graphic assets

## �🚀 Features

### Core Functionality
- ✅ Create and edit memory entries
- ✅ Search and filter memories by tags, content, and date
- ✅ Mark memories as important
- ✅ Delete memories with confirmation
- ✅ Offline-first architecture

### Media Support
- ✅ Capture images from camera
- ✅ Select images from gallery
- ✅ View image attachments in detail
- ✅ Automatic file cleanup

### Voice Input
- ✅ Real-time speech-to-text transcription
- ✅ Multiple microphone support
- ✅ Configurable language recognition
- ✅ Ambient noise calibration

### Data Management
- ✅ Local SQLite database
- ✅ Efficient indexing and search
- ✅ Data export/import capabilities
- ✅ Automatic backup and recovery

## 🛠️ Technology Stack

### Mobile App (Flutter)
- **Framework**: Flutter 3.41.6
- **Language**: Dart
- **Database**: SQLite (sqflite)
- **State Management**: Provider pattern
- **File System**: path_provider

### Voice Service (Python)
- **Runtime**: Python 3.11+
- **Speech Engine**: Google Speech Recognition
- **AI Service**: Groq LLM API (Llama 3 model)
- **Database**: PostgreSQL with psycopg2
- **Audio Library**: PyAudio
- **Web Framework**: Built-in HTTP server
- **API**: RESTful JSON endpoints

### Development Tools
- **IDE**: Visual Studio Code
- **Version Control**: Git
- **Package Management**: pub (Flutter), pip (Python)
- **Build System**: Gradle (Android)

## 📦 Installation & Setup

### Prerequisites
- Flutter SDK (3.41.6+)
- Python 3.11+
- Android Studio / Xcode for mobile development
- Git

### 1. Clone Repository
```bash
git clone <repository-url>
cd personal-memory-organizer
```

### 2. Flutter App Setup
```bash
cd personal_memory_organizer

# Install dependencies
flutter pub get

# Run on connected device/emulator
flutter run
```

### 3. Voice Service Setup
```bash
cd voice_service

# Install Python dependencies
pip install -r requirements.txt

# Install PyAudio (system audio library)
# Windows:
pip install pyaudio
# macOS:
# brew install portaudio && pip install pyaudio
# Linux:
# sudo apt-get install python3-pyaudio
```

### 4. Start Voice Service
```bash
# Option 1: Using batch script (Windows)
start_voice_service.bat

# Option 2: Direct command
cd voice_service
python voice_recognition_service.py --port 3000
```

## 🎮 Usage

### Basic Memory Management
1. **Add Memory**: Tap the "+" button to create a new memory
2. **Voice Input**: Tap the microphone icon to dictate content
3. **Add Media**: Use camera/gallery buttons to attach images
4. **Search**: Use the search bar to find memories by content or tags
5. **Filter**: Apply filters for important memories or date ranges

### Voice Recognition
1. **Start Service**: Run the Python voice service on port 3000
2. **Calibrate**: First use calibrates microphone for ambient noise
3. **Dictate**: Tap microphone in add/edit screen and speak
4. **Transcribe**: Speech is automatically converted to text

### Media Attachments
1. **Capture**: Use camera button for new photos
2. **Gallery**: Select existing images from device
3. **View**: Tap attachments to view full-size images
4. **Zoom**: Pinch to zoom in image viewer

## 🔧 Configuration

### Voice Service Settings
Edit `voice_service/voice_recognition_service.py`:
```python
# Adjust recognition settings
self.recognizer.energy_threshold = 300  # Audio sensitivity
self.recognizer.pause_threshold = 0.8   # Pause detection (seconds)
```

### Flutter App Settings
Edit `personal_memory_organizer/lib/services/voice_recognition_service.dart`:
```dart
// Change voice service URL if needed
VoiceRecognitionService({this.baseUrl = 'http://localhost:3000'});
```

## 🧪 Testing

### Voice Service Testing
```bash
cd voice_service
python test_client.py
```

### Flutter App Testing
```bash
cd personal_memory_organizer
flutter test
```

### Integration Testing
1. Start voice service on port 3000
2. Run Flutter app
3. Test voice input functionality
4. Verify media attachments work

## 📊 API Reference

### Voice Service Endpoints

#### GET /status
Get service status and available microphones.

#### GET /microphones
List all available audio input devices.

#### POST /calibrate
Calibrate microphone for ambient noise.
```json
{
  "microphone_index": 0
}
```

#### POST /listen
Start speech recognition and return transcription.
```json
{
  "microphone_index": 0,
  "timeout": 10,
  "language": "en-US"
}
```

## 🐛 Troubleshooting

### Voice Service Issues
- **"Permission denied"**: Run as administrator or use different port
- **"No microphones found"**: Check audio device settings
- **"PyAudio not installed"**: Install system audio libraries
- **Poor recognition**: Calibrate microphone and reduce background noise

### Flutter App Issues
- **Build fails**: Run `flutter clean` and `flutter pub get`
- **Voice not working**: Ensure Python service is running on port 3000
- **Media permissions**: Grant camera/gallery permissions in device settings

### Common Errors
- **Connection refused**: Voice service not running or wrong port
- **Audio device busy**: Close other audio applications
- **Speech not detected**: Speak louder or calibrate microphone

## 📈 Performance

### Database Optimization
- Indexed search columns for fast queries
- Efficient memory loading with pagination
- Automatic cleanup of orphaned attachments

### Voice Processing
- Real-time audio processing with low latency
- Configurable timeouts to prevent hanging
- Background service architecture

### Media Handling
- Lazy loading of image thumbnails
- Automatic compression for storage efficiency
- Cleanup routines prevent storage bloat

## 🔒 Security & Privacy

- **Local Storage**: All data stored locally on device
- **No Cloud Sync**: No data transmitted to external servers
- **Audio Privacy**: Voice data processed locally only
- **File Permissions**: Minimal required permissions only

## 🚀 Deployment

### Android APK
```bash
flutter build apk --release
```

### iOS App Store
```bash
flutter build ios --release
```

### Voice Service Packaging
Consider packaging the Python service as:
- Desktop application (PyInstaller)
- System service (Windows Service, systemd)
- Docker container

## 📝 Development Notes

### Phase 1 Challenges Solved
- SQLite schema design and migrations
- Flutter state management patterns
- Search implementation with FTS
- File system integration

### Phase 2 Challenges Solved
- Flutter speech packages compatibility issues
- Cross-platform audio processing
- HTTP service architecture
- Real-time UI feedback for voice input

### Phase 3 Planned Features
- Background notification scheduling
- Reminder persistence across app restarts
- Smart reminder suggestions
- Calendar integration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with proper testing
4. Submit a pull request

### Code Style
- Flutter: Follow official Dart style guide
- Python: Follow PEP 8 conventions
- Commit messages: Clear and descriptive

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Flutter team for the amazing framework
- Python speech_recognition library maintainers
- SQLite for reliable local storage
- Open source community for invaluable tools

---

**Status**: Phase 2 Complete ✅ | Phase 3 In Progress 🔄
**Last Updated**: December 2024