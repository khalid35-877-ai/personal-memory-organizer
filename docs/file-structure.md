# Memora File Structure

This document describes the refined file structure for the Memora Flutter project.

## Root

- `.env` - environment variables for the Python voice/Ai service and PostgreSQL configuration
- `.env.example` - template for environment settings
- `.gitignore` - ignored files for the repository
- `README.md` - main project documentation
- `docs/` - supporting documentation files
- `personal_memory_organizer/` - main Flutter application
- `voice_service/` - Python voice recognition and AI server

## Flutter App: `personal_memory_organizer/`

- `lib/main.dart` - application entrypoint and theme setup
- `lib/models/` - data model definitions, including `MemoryEntry`
- `lib/repositories/` - persistence and business logic layer
- `lib/screens/` - app screens and user flow
- `lib/services/` - services such as media management and voice recognition
- `lib/widgets/` - reusable UI components, including `LogoHeader`
- `assets/images/` - app logo and custom image assets

## Python Service: `voice_service/`

- `voice_recognition_service.py` - speech-to-text and REST service implementation
- `ai_service.py` - AI processing with Groq LLM integration
- `database_service.py` - PostgreSQL database integration and queries
- `config.py` - environment configuration loader
- `requirements.txt` - Python dependency list
- `README.md` - voice service documentation

## Notes

- The new `lib/widgets/` folder is used for shared UI components and branding.
- The new `lib/screens/splash_screen.dart` provides a branded startup flow before entering the memory list.
- `README.md` now includes a clear project layout section to reflect the refined structure.
