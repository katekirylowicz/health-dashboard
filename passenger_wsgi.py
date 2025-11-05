import imp
import os
import sys
import io

# Set UTF-8 encoding for stdout/stderr to handle Polish characters
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.dirname(__file__))

wsgi = imp.load_source('wsgi', 'app/app.py')
application = wsgi.application
