#!/bin/bash

# Nous Backend Quick Start Script
# Run this to set up and start the backend

echo "🧠 Nous Backend Setup"
echo "===================="
echo ""

# Check Python version
echo "✓ Checking Python version..."
python3 --version

# Create virtual environment
echo "✓ Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "✓ Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "✓ Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "✓ Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env with your DATABASE_URL and OPENAI_API_KEY"
else
    echo "✓ .env file already exists"
fi

echo ""
echo "================================"
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Make sure PostgreSQL is running"
echo "2. Create the 'nous' database"
echo "3. Edit .env with your credentials"
echo "4. Run: python main.py"
echo ""
echo "API docs will be at: http://localhost:8000/docs"
echo "================================"
