#!/bin/bash

# Setup script for AI-Driven BRD Generator
# This script automates the entire setup process

echo "======================================================================"
echo "AI-DRIVEN BRD GENERATOR - AUTOMATED SETUP"
echo "======================================================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Python is installed
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 is not installed${NC}"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✓ Python ${PYTHON_VERSION} found${NC}"
echo ""

# Create virtual environment
echo "Step 1: Creating virtual environment..."
if [ -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment already exists${NC}"
else
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi
echo ""

# Activate virtual environment
echo "Step 2: Activating virtual environment..."
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Upgrade pip
echo "Step 3: Upgrading pip..."
pip install --upgrade pip --quiet
echo -e "${GREEN}✓ Pip upgraded${NC}"
echo ""

# Install dependencies
echo "Step 4: Installing dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt --quiet

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ All dependencies installed${NC}"
else
    echo -e "${RED}✗ Failed to install dependencies${NC}"
    echo "Try running: pip install -r requirements.txt"
    exit 1
fi
echo ""

# Download NLTK data
echo "Step 5: Downloading NLTK data..."
python3 << EOF
import nltk
import sys

try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)
    print("✓ NLTK data downloaded")
except Exception as e:
    print(f"✗ Failed to download NLTK data: {e}")
    sys.exit(1)
EOF
echo ""

# Download dataset
echo "Step 6: Downloading PROMISE_exp dataset..."
python3 download_dataset.py

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dataset ready${NC}"
else
    echo -e "${YELLOW}⚠ Dataset download may have failed${NC}"
    echo "You can download manually from:"
    echo "https://github.com/AleksandarMitrevski/se-requirements-classification"
fi
echo ""

# Train models
echo "Step 7: Training machine learning models..."
echo "This will take 5-10 minutes..."
python3 train_models.py

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Models trained and saved${NC}"
else
    echo -e "${RED}✗ Model training failed${NC}"
    echo "Check the error messages above"
    exit 1
fi
echo ""

# Final message
echo "======================================================================"
echo -e "${GREEN}✓ SETUP COMPLETE!${NC}"
echo "======================================================================"
echo ""
echo "To start the application:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run the app: python app.py"
echo "  3. Open browser to: http://localhost:7860"
echo ""
echo "For help, see QUICKSTART.md"
echo "======================================================================"
