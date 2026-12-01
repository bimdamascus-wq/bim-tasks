@echo off
cd /d "C:\BIM_Tasks\Server"
if not exist "C:\BIM_Tasks\Server\logs" mkdir "C:\BIM_Tasks\Server\logs"
rem External gateway behind the tunnel: no workers here, otherwise reminders and backups run twice.
set BIM_GATEWAY=external
set BIM_PORT=8798
set BIM_COOKIE_SECURE=1
echo [%date% %time%] BIM Tasks External starting on 8798>>"C:\BIM_Tasks\Server\logs\server-external.log"
"C:\BIM_Tasks\Server\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8798 >>"C:\BIM_Tasks\Server\logs\server-external.log" 2>&1
