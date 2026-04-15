@echo off
echo Booting OptiPravah AI Engine on port 8000...
start cmd /k "python -m uvicorn backend.api.main:app"

echo Booting OptiPravah Visual Dashboard on port 8086...
cd frontend
start cmd /k "python -m http.server 8086"

echo Opening Dashboard in your browser...
timeout /t 3
start http://127.0.0.1:8086
