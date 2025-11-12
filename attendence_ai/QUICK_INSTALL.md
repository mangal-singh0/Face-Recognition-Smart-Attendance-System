# Quick Installation Guide for dlib

## The Problem
dlib requires system libraries to compile. The CMake compatibility issue has been fixed in the installation script.

## Recommended Solution (Requires sudo)

### Step 1: Install System Dependencies
```bash
sudo apt update
sudo apt install -y build-essential cmake pkg-config
sudo apt install -y libopenblas-dev liblapack-dev
sudo apt install -y libx11-dev libgtk-3-dev
sudo apt install -y python3-dev
```

### Step 2: Install dlib
```bash
cd /home/tx0922/Videos/ai_project/attendence_ai
python3 fix_and_install_dlib.py
```

This will:
- Download dlib source
- Patch CMake compatibility issues
- Build and install dlib (takes 10-30 minutes)

### Step 3: Install Remaining Dependencies
```bash
pip3 install -r requirements.txt
```

### Step 4: Verify Installation
```bash
python3 -c "import dlib; print('dlib version:', dlib.__version__)"
python3 -c "import face_recognition; print('face_recognition installed successfully')"
```

## Alternative: One-Line Installation Script

Run the automated script (requires sudo for system dependencies):
```bash
cd /home/tx0922/Videos/ai_project/attendence_ai
sudo bash install_dependencies.sh
pip3 install -r requirements.txt
```

## If Installation Fails

### Check Missing Dependencies
```bash
python3 check_dependencies.py
```

### Manual Build (if automatic fails)
1. Install system dependencies (see Step 1 above)
2. Download and patch dlib manually:
   ```bash
   python3 fix_and_install_dlib.py
   ```

## After Successful Installation

1. **Capture student images:**
   ```bash
   python3 capture_images.py 101 -n 30
   ```

2. **Train face encodings:**
   ```bash
   python3 train_encodings.py dataset dataset/encodings.pkl
   ```

3. **Start the application:**
   ```bash
   ./run_servers.sh
   ```

4. **Access the web interface:**
   - Frontend: http://localhost:5000
   - Backend API: http://localhost:8000

## Troubleshooting

### Build takes too long
- dlib compilation is CPU-intensive and can take 10-30 minutes
- Be patient, this is normal
- You can monitor progress in the terminal

### "Could NOT find" errors
- Install the missing library: `sudo apt install -y <library-name>-dev`
- Common libraries: libopenblas-dev, liblapack-dev, libx11-dev

### CMake errors
- The fix_and_install_dlib.py script should handle this
- If issues persist, ensure CMake 3.10+ is installed: `cmake --version`

### Memory errors during build
- Close other applications
- Build uses significant RAM (2-4GB recommended)

