#!/bin/bash

# Teams Interview Bot - Setup Script for Linux/Mac
# This script sets up the development environment

set -e

echo "======================================"
echo "Teams Interview Bot - Setup"
echo "======================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python: $python_version"

if ! python3 -c 'import sys; assert sys.version_info >= (3, 8)' 2>/dev/null; then
    echo "Error: Python 3.8 or higher is required"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created"
else
    echo "Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Install Playwright browsers
echo ""
echo "Installing Playwright browsers..."
playwright install chromium

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p data/recordings
mkdir -p data/transcripts
mkdir -p data/reports
mkdir -p data/backups
mkdir -p logs

# Copy environment file if it doesn't exist
echo ""
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env file with your credentials"
else
    echo ".env file already exists"
fi

# Set permissions
echo ""
echo "Setting permissions..."
chmod +x main.py
chmod +x scripts/*.sh

echo ""
echo "======================================"
echo "Setup completed successfully!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your Teams credentials and API keys"
echo "2. Edit config/questions.json with your interview questions"
echo "3. Activate virtual environment: source venv/bin/activate"
echo "4. Run the bot: python main.py"
echo ""
echo "For more information, see README.md"
echo ""
