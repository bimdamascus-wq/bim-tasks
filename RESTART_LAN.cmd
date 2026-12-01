@echo off
call "C:\BIM_Tasks\Server\STOP_LAN.cmd"
timeout /t 2 /nobreak >nul
start "" /min "C:\BIM_Tasks\Server\RUN_LAN.cmd"
