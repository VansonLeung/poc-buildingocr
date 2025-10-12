#!/bin/bash

# Quick Start Script for Building Defect Detection POC

echo "=========================================="
echo "Building Defect Detection POC"
echo "Quick Start Setup"
echo "=========================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo -e "\n${YELLOW}Checking Python version...${NC}"
python3 --version

# Create virtual environment
echo -e "\n${YELLOW}Creating virtual environment...${NC}"
python3 -m venv venv

# Activate virtual environment
echo -e "\n${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate

# Upgrade pip
echo -e "\n${YELLOW}Upgrading pip...${NC}"
pip install --upgrade pip

# Install dependencies
echo -e "\n${YELLOW}Installing dependencies...${NC}"
echo "This may take several minutes..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo -e "\n${YELLOW}Creating .env file...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ Created .env file${NC}"
    echo -e "${YELLOW}Please edit .env and add your API keys!${NC}"
fi

# Create directories
echo -e "\n${YELLOW}Creating directories...${NC}"
mkdir -p data/{raw,processed,uploads,outputs,training}
mkdir -p models/{yolo,sam}
mkdir -p logs

# Download YOLO11 base model
echo -e "\n${YELLOW}Downloading YOLO11 base model...${NC}"
python3 << EOF
try:
    from ultralytics import YOLO
    model = YOLO("yolo11n.pt")
    print("✓ YOLO11 model downloaded")
except Exception as e:
    print(f"Note: YOLO11 model will be downloaded on first use")
EOF

echo -e "\n${GREEN}=========================================="
echo "Setup Complete!"
echo "==========================================${NC}"

echo -e "\nNext steps:"
echo "1. Edit .env file and add your API keys"
echo "2. Run examples: python examples.py"
echo "3. Read documentation in docs/ folder"
echo ""
echo "To activate the environment later:"
echo "  source venv/bin/activate"
echo ""
echo "To deactivate:"
echo "  deactivate"

echo -e "\n${GREEN}Happy coding!${NC}"
