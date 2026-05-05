@echo off
echo Starting Personal Memory Organizer Voice Service...
echo.
echo This service provides speech-to-text functionality for the Flutter app.
echo Make sure you have Python and the required dependencies installed.
echo.
echo Press Ctrl+C to stop the service.
echo.

cd /d "%~dp0voice_service"
python voice_recognition_service.py --port 3000

pause