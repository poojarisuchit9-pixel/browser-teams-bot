#!/bin/bash

# Quick run script for Teams Interview Bot

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Run the bot
python main.py "$@"
