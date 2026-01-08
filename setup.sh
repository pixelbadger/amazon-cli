#!/bin/bash

# Amazon CLI Setup Script

echo "=========================================="
echo "Amazon CLI - Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Create virtual environment (optional but recommended)
read -p "Create virtual environment? (recommended) [Y/n]: " create_venv
create_venv=${create_venv:-Y}

if [[ $create_venv =~ ^[Yy]$ ]]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv

    echo "Activating virtual environment..."
    source venv/bin/activate

    echo "✓ Virtual environment created and activated"
    echo "  To activate later, run: source venv/bin/activate"
fi

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "✗ Failed to install dependencies"
    exit 1
fi

echo "✓ Dependencies installed"

# Install Playwright browsers
echo ""
echo "Installing Playwright browsers..."
playwright install chromium

if [ $? -ne 0 ]; then
    echo "✗ Failed to install Playwright browsers"
    exit 1
fi

echo "✓ Playwright browsers installed"

# Make CLI executable
echo ""
echo "Making CLI executable..."
chmod +x amazon_cli.py

echo "✓ Setup complete!"
echo ""
echo "=========================================="
echo "Usage:"
echo "=========================================="
echo ""
echo "Interactive mode (recommended):"
echo "  python amazon_cli.py interactive"
echo ""
echo "Or use individual commands:"
echo "  python amazon_cli.py login"
echo "  python amazon_cli.py list-orders"
echo "  python amazon_cli.py repurchase"
echo ""
echo "For help:"
echo "  python amazon_cli.py --help"
echo ""
echo "=========================================="
