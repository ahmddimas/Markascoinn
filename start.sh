#!/bin/bash
echo "=================================="
echo "🚀 MARKASCOIN - STARTING..."
echo "=================================="

cd "$(dirname "$0")"

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q flask flask-sqlalchemy flask-login flask-wtf flask-migrate flask-socketio flask-caching flask-compress python-dotenv requests pillow python-slugify bleach eventlet pytz 2>/dev/null

# Run
echo ""
echo "✅ Starting server..."
python run.py
