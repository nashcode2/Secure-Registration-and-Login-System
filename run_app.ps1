# run_app.ps1 — activates venv and runs the app (PowerShell)
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned -Force
& .\.venv\Scripts\Activate.ps1
python .\source_code\app.py
