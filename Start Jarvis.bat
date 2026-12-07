@echo off
title Jarvis - keep this window open
cd /d "%~dp0openjarvis"
echo Jarvis is opening in your browser. Close this window to stop it.
rem Start the local AI engine (Ollama) in the background if it is not already running.
curl.exe -s -m 3 http://127.0.0.1:11434/api/version >nul 2>&1
if errorlevel 1 (
  where ollama >nul 2>&1 && start "" /min ollama serve
  timeout /t 3 /nobreak >nul
)
".venv\Scripts\python.exe" assistant\server.py
if errorlevel 1 pause
