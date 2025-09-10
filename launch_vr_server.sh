#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
echo "🎮 Starting VR Interface Server..."
echo "🌐 Server will be available at: http://localhost:8000"
python src/inference/vr_interface.py
