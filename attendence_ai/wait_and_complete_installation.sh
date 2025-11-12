#!/bin/bash
# Wait for dlib installation to complete, then install remaining requirements

echo "=========================================="
echo "Waiting for dlib installation to complete"
echo "=========================================="
echo ""

MAX_WAIT=3600  # 60 minutes max wait time
ELAPSED=0
CHECK_INTERVAL=30  # Check every 30 seconds

while [ $ELAPSED -lt $MAX_WAIT ]; do
    # Check if dlib is installed
    if python3 -c "import dlib; print('✅ dlib installed! Version:', dlib.__version__)" 2>/dev/null; then
        echo ""
        echo "=========================================="
        echo "✅ dlib installation completed!"
        echo "=========================================="
        echo ""
        
        # Install remaining requirements
        echo "Installing remaining requirements..."
        pip3 install -r requirements.txt
        
        echo ""
        echo "=========================================="
        echo "✅ All dependencies installed!"
        echo "=========================================="
        echo ""
        
        # Verify all key packages
        echo "Verifying installation:"
        python3 -c "import dlib; print('✅ dlib:', dlib.__version__)" 2>/dev/null || echo "❌ dlib not found"
        python3 -c "import face_recognition; print('✅ face_recognition: installed')" 2>/dev/null || echo "❌ face_recognition not found"
        python3 -c "import cv2; print('✅ opencv-python:', cv2.__version__)" 2>/dev/null || echo "❌ opencv-python not found"
        python3 -c "import flask; print('✅ Flask:', flask.__version__)" 2>/dev/null || echo "❌ Flask not found"
        
        echo ""
        echo "=========================================="
        echo "Next Steps:"
        echo "=========================================="
        echo "1. Capture student images:"
        echo "   python3 capture_images.py 101 -n 30"
        echo ""
        echo "2. Train face encodings:"
        echo "   python3 train_encodings.py dataset dataset/encodings.pkl"
        echo ""
        echo "3. Start the application:"
        echo "   ./run_servers.sh"
        echo ""
        echo "4. Access the web interface:"
        echo "   http://localhost:5000"
        echo ""
        
        exit 0
    fi
    
    # Check if installation process is still running
    if ! pgrep -f "fix_and_install_dlib|setup.py.*dlib|cmake.*dlib" > /dev/null; then
        echo ""
        echo "⚠️  Installation process appears to have stopped, but dlib is not installed."
        echo "   Check for errors in the installation output."
        echo ""
        echo "   You can try running the installation again:"
        echo "   python3 fix_and_install_dlib.py"
        echo ""
        exit 1
    fi
    
    # Show progress
    MINUTES=$((ELAPSED / 60))
    SECONDS=$((ELAPSED % 60))
    printf "\r⏳ Waiting for installation... (%d:%02d elapsed) - Installation in progress..." $MINUTES $SECONDS
    
    sleep $CHECK_INTERVAL
    ELAPSED=$((ELAPSED + CHECK_INTERVAL))
done

echo ""
echo "❌ Timeout waiting for installation to complete."
echo "   The installation may still be running. Check manually:"
echo "   python3 -c 'import dlib; print(dlib.__version__)'"
echo ""
exit 1

