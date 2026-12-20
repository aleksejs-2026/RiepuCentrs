@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv || python -m venv .venv || goto failed
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
".venv\Scripts\python.exe" configure.py || goto failed
echo Open http://127.0.0.1:8000 in your browser. Stop with Ctrl+C.
".venv\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8000 || goto failed
exit /b
:failed
echo Check your Python 3.12 installation and internet connection.
pause
exit /b 1
