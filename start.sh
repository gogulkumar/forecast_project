#!/bin/bash

# Forecast AI Chatbot - Startup Script

echo "🤖 Starting AI Forecasting Chatbot..."
echo "=================================="

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your OpenAI API key"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install/update requirements
echo "📥 Installing dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads processed_data models

# Check OpenAI API key
if grep -q "your-openai-api-key-here" .env; then
    echo "⚠️  WARNING: Please set your OpenAI API key in .env file!"
fi

echo ""
echo "✅ Setup complete!"
echo "=================================="
echo ""
echo "🚀 Starting Flask application..."
echo "📱 Open your browser to: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run the application
python -m app.main
