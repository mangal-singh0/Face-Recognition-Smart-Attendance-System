#!/bin/bash
# Check dlib installation status

echo "=========================================="
echo "dlib Installation Status Checker"
echo "=========================================="
echo ""

# Check if dlib is installed
echo "1. Checking if dlib is installed..."
if python3 -c "import dlib; print('✅ dlib is installed: version', dlib.__version__)" 2>/dev/null; then
    echo "   Status: INSTALLED"
    exit 0
else
    echo "   Status: NOT INSTALLED"
fi

echo ""
echo "2. Checking if installation is in progress..."
if pgrep -f "fix_and_install_dlib\|setup.py.*dlib\|cmake.*dlib" > /dev/null; then
    echo "   Status: INSTALLATION IN PROGRESS"
    echo ""
    echo "   Running processes:"
    ps aux | grep -E "fix_and_install_dlib|setup.py.*dlib|cmake.*dlib" | grep -v grep | head -5
    echo ""
    echo "   ⏳ Please wait... dlib compilation can take 10-30 minutes."
    echo "   You can monitor progress in the terminal where you started the installation."
else
    echo "   Status: NO INSTALLATION RUNNING"
    echo ""
    echo "   To start installation, run:"
    echo "   python3 fix_and_install_dlib.py"
fi

echo ""
echo "3. Checking system dependencies..."
python3 check_dependencies.py 2>/dev/null || echo "   Run: python3 check_dependencies.py"

echo ""
echo "=========================================="

