#!/bin/bash

echo "=========================================="
echo "Calendar Entry Agentic Workflow Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing requirements..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo "⚠️  Please edit .env and add your API keys and credentials"
else
    echo ""
    echo "✓ .env file already exists"
fi

# Initialize database
echo ""
echo "Initializing database..."
python3 -c "import database; print('Database initialized successfully')"

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Edit .env file with your credentials:"
echo "   - Add ANTHROPIC_API_KEY or OPENAI_API_KEY"
echo "   - Add EMAIL_ADDRESS and EMAIL_PASSWORD"
echo "   - Add social media API keys (optional)"
echo ""
echo "2. Setup Google Calendar API:"
echo "   - Download credentials.json from Google Cloud Console"
echo "   - Place it in this directory"
echo ""
echo "3. Test the workflow:"
echo "   source venv/bin/activate"
echo "   python main.py --mode once"
echo ""
echo "4. Run continuously:"
echo "   python main.py --mode continuous"
echo ""
echo "For more information, see README.md"
echo ""
