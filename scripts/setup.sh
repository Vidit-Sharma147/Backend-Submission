#!/bin/bash
# Setup script for the Organization Management Service

echo "Setting up Organization Management Service..."

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env file from template if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please update .env with your MongoDB URI and JWT secret"
fi

echo "Setup complete! Run 'source venv/bin/activate' to activate the virtual environment"
echo "Then run 'uvicorn app.main:app --reload --port 8000' to start the server"
