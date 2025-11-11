#!/bin/bash
# Shell script wrapper to run merge_video.py
# Usage: ./merge_video.sh or bash merge_video.sh

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python3 is not installed!"
    exit 1
fi

# Run Python script
python3 "$(dirname "$0")/merge_video.py"

