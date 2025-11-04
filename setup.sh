#!/bin/bash

# Setup script for Quantum Load Balancing project
# For macOS/Linux

echo "=========================================="
echo "Quantum Load Balancing - Setup Script"
echo "=========================================="

# Check Python version
echo ""
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Check if version is >= 3.10
required_version="3.10"
if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then 
    echo "Error: Python 3.10 or higher required"
    exit 1
fi

echo "✓ Python version OK"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Skipping."
else
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo ""
echo "Creating project directories..."
mkdir -p data
mkdir -p results/plots
mkdir -p results/logs
echo "✓ Directories created"

# Run quick demo
echo ""
echo "=========================================="
echo "Running quick demo to verify installation..."
echo "=========================================="
python demo.py

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "Setup completed successfully! ✨"
    echo "=========================================="
    echo ""
    echo "Next steps:"
    echo "  1. Activate environment: source venv/bin/activate"
    echo "  2. Run experiment: python src/main.py"
    echo "  3. View results: ls results/"
    echo ""
else
    echo ""
    echo "Setup completed with errors. Please check the output above."
    exit 1
fi
