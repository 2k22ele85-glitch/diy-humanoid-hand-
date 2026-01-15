#!/bin/bash

# Installation script for DIY Humanoid Hand Control System
# For Raspberry Pi 4

echo "=========================================="
echo "DIY Humanoid Hand - Installation Script"
echo "=========================================="
echo ""

# Check if running on Raspberry Pi
if [ ! -f /proc/device-tree/model ]; then
    echo "⚠ Warning: This script is designed for Raspberry Pi"
    echo "  System may work on other platforms but GPIO features will be limited"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "Step 1: Updating system packages..."
sudo apt-get update -qq
echo "✓ System updated"

echo ""
echo "Step 2: Installing system dependencies..."
sudo apt-get install -y python3-pip python3-opencv python3-yaml
echo "✓ System dependencies installed"

echo ""
echo "Step 3: Installing Python packages..."
pip3 install --user -r requirements.txt
echo "✓ Python packages installed"

echo ""
echo "Step 4: Setting up environment..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ Created .env file (edit this file to add API keys)"
else
    echo "✓ .env file already exists"
fi

echo ""
echo "Step 5: Checking GPIO permissions..."
if groups $USER | grep -q gpio; then
    echo "✓ User already in gpio group"
else
    echo "Adding user to gpio group..."
    sudo usermod -a -G gpio $USER
    echo "⚠ GPIO group added. Please log out and back in for changes to take effect"
fi

echo ""
echo "Step 6: Running hardware tests..."
echo ""
echo "Test 1: Configuration file"
if python3 -c "import yaml; yaml.safe_load(open('config.yaml'))" 2>/dev/null; then
    echo "  ✓ Configuration file is valid"
else
    echo "  ❌ Configuration file has errors"
fi

echo ""
echo "Test 2: Python modules"
if python3 -m py_compile *.py 2>/dev/null; then
    echo "  ✓ All Python modules are valid"
else
    echo "  ❌ Some Python modules have syntax errors"
fi

echo ""
echo "=========================================="
echo "Installation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Connect your hardware (see WIRING_GUIDE.md)"
echo "2. Run hardware tests:"
echo "   - Camera: python3 test_camera.py"
echo "   - Servos: python3 test_servos.py"
echo "   - AI API: python3 test_ai.py"
echo "3. Start the application: python3 main.py"
echo ""
echo "For detailed instructions, see:"
echo "  - QUICK_START.md - Quick start guide"
echo "  - README.md - Full documentation"
echo "  - WIRING_GUIDE.md - Hardware wiring details"
echo ""
echo "If you added yourself to gpio group, log out and back in"
echo "=========================================="
