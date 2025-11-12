#!/bin/bash
# Complete installation script for Attendance AI dependencies
# This script will install system dependencies and Python packages

set -e

echo "=========================================="
echo "Attendance AI - Dependency Installation"
echo "=========================================="
echo ""

# Check if running with sudo
if [ "$EUID" -ne 0 ]; then 
    echo "⚠️  This script requires sudo privileges to install system dependencies."
    echo "Please run: sudo bash install_dependencies.sh"
    echo ""
    echo "Alternatively, you can install dependencies manually:"
    echo "  sudo apt update"
    echo "  sudo apt install -y build-essential cmake pkg-config"
    echo "  sudo apt install -y libopenblas-dev liblapack-dev"
    echo "  sudo apt install -y libx11-dev libgtk-3-dev"
    echo "  sudo apt install -y python3-dev"
    echo ""
    exit 1
fi

echo "Step 1: Updating package lists..."
apt update

echo ""
echo "Step 2: Installing build essentials..."
apt install -y build-essential cmake pkg-config

echo ""
echo "Step 3: Installing math libraries..."
apt install -y libopenblas-dev liblapack-dev

echo ""
echo "Step 4: Installing X11 and GUI libraries..."
apt install -y libx11-dev libgtk-3-dev

echo ""
echo "Step 5: Installing Python development headers..."
apt install -y python3-dev

echo ""
echo "Step 6: Installing Python build tools..."
pip3 install --upgrade pip setuptools wheel cmake ninja

echo ""
echo "✅ System dependencies installed successfully!"
echo ""
echo "Now run the following to install Python packages:"
echo "  cd /home/tx0922/Videos/ai_project/attendence_ai"
echo "  pip3 install -r requirements.txt"
echo ""

