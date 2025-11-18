#!/bin/bash

# BHA Policy Monitoring Backend - Quick Start Script

echo "🏥 BHA Policy Monitoring Backend"
echo "================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt

# Check environment variables
if [ ! -f "../.env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Please create .env with required variables"
    exit 1
fi

echo "✅ Environment ready!"
echo ""
echo "📊 Database Setup:"
echo "   Run schema.sql in Supabase SQL Editor first!"
echo ""
echo "🚀 Starting FastAPI server..."
echo "   API: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo ""

# Run the application
python -m app.main
