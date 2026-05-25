# Secure Auth System — Deployment Guide

This repo contains a Flask-based registration/login system (SQLite) intended for a class project. The app lives in `source_code/` with templates and static files.

## Local run (development)

```powershell
# activate your venv
.\.venv\Scripts\Activate.ps1
# run the app (dev)
python app.py
```

## Prepare for deployment to PythonAnywhere

1. Ensure you have a GitHub repo or upload files manually.
2. Ensure `requirements.txt` exists at the repository root (this repo includes one).
3. On PythonAnywhere:
   - Create a free account and go to the **Web** tab.
   - Create a new web app → choose **Manual configuration** → **Python 3.11** (or matching `runtime.txt`).
   - In the **Files** section, upload or clone your repository to your home directory.
   - Set the **Working directory** to your project folder (the folder containing `app.py`).
   - Configure the virtualenv (optional) and install requirements:

```bash
# on PythonAnywhere console
python3 -m venv myvenv
source myvenv/bin/activate
pip install -r /home/youruser/yourproject/requirements.txt
```

   - Edit the WSGI configuration file (from the Web tab) and point it to the Flask `app` object in `app.py`:

```python
import sys
path = '/home/youruser/yourproject'
if path not in sys.path:
    sys.path.insert(0, path)
from app import app as application
```

   - Add a static files mapping: map `/static` to `/home/youruser/yourproject/source_code/static`.
   - Reload the web app and visit the provided URL.

## Notes
- SQLite file is located at `source_code/users.db` (writable on PythonAnywhere home directory). If you prefer, you can migrate to a hosted DB (Postgres) for multi-instance deployments.
- Keep `PEPPER` secret in production (prefer environment variables). For this project the pepper is in source code for demonstration only.

If you want, I can:
- create a GitHub repo and push your project (you'll need to provide a link or grant access), or
- prepare the commands and exact WSGI file text for PythonAnywhere based on your PythonAnywhere username.
