#!/usr/bin/env python
"""
Script to run the Flask application
"""
from app import app

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
