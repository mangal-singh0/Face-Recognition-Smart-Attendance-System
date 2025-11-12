# Installing dlib - Step by Step Guide

## Problem
dlib requires system libraries and a compatible CMake version to build from source.

## Solution 1: Install System Dependencies (Recommended)

Run the installation script with sudo:

```bash
cd /home/tx0922/Videos/ai_project/attendence_ai
sudo bash install_dependencies.sh
```

Then install Python packages:

```bash
pip3 install -r requirements.txt
```

## Solution 2: Manual Installation

If you prefer to install manually:

### Step 1: Install System Dependencies
```bash
sudo apt update
sudo apt install -y build-essential cmake pkg-config
sudo apt install -y libopenblas-dev liblapack-dev
sudo apt install -y libx11-dev libgtk-3-dev
sudo apt install -y python3-dev
```

### Step 2: Upgrade Python Build Tools
```bash
pip3 install --upgrade pip setuptools wheel cmake ninja
```

### Step 3: Install dlib
```bash
pip3 install dlib==19.24.2
```

### Step 4: Install Remaining Requirements
```bash
pip3 install -r requirements.txt
```

## Solution 3: Use Pre-built Wheel (if available)

Check if a pre-built wheel is available for your platform:

```bash
pip3 install --only-binary :all: dlib==19.24.2
```

If that doesn't work, you'll need to build from source using Solution 1 or 2.

## Verification

After installation, verify dlib is working:

```bash
python3 -c "import dlib; print('dlib version:', dlib.__version__)"
```

## Troubleshooting

### CMake Version Issues
If you encounter CMake compatibility issues:
- Ensure you have CMake 3.10 or higher
- The pip-installed cmake (4.1.2) should work, but dlib's build process may not use it automatically

### Missing Libraries
If build fails with "Could NOT find" errors:
- Install the missing library using: `sudo apt install -y <library-name>-dev`
- Common libraries: libopenblas-dev, liblapack-dev, libx11-dev

### Build Timeout
dlib compilation can take 10-30 minutes. Be patient!

## After Successful Installation

Once dlib is installed:
1. Capture student images: `python3 capture_images.py 101 -n 30`
2. Train encodings: `python3 train_encodings.py dataset dataset/encodings.pkl`
3. Start the application and test face recognition

