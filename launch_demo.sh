#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
echo "🎬 Starting Government VR Medical Training Demo..."
python demo_quick.py
