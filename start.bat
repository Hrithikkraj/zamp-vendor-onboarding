@echo off
start "Zamp Backend" powershell.exe -NoExit -Command "Set-Location '%~dp0backend'; .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload"
start "Zamp Frontend" powershell.exe -NoExit -Command "Set-Location '%~dp0frontend'; npm run dev"
