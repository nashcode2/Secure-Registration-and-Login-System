"""
WSGI configuration for PythonAnywhere deployment
This file exposes the Flask app for PythonAnywhere's web server
"""

import os
import sys

# Add the project directory to the Python path
project_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_dir)

# Import the Flask app from app.py
from app import app

# PythonAnywhere requires the application to be named 'application'
application = app
