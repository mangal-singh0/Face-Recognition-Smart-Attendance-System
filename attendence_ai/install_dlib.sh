#!/bin/bash
# Script to install dlib with CMake compatibility fix

set -e

echo "=== Installing dlib with CMake fix ==="

# Create temporary directory
TMPDIR=$(mktemp -d)
cd "$TMPDIR"

echo "Downloading dlib source..."
python3 -m pip download --no-deps dlib==19.24.2

echo "Extracting dlib..."
tar -xzf dlib-*.tar.gz
cd dlib-*

# Fix the pybind11 CMakeLists.txt issue
PYBIND11_CMAKE="dlib/external/pybind11/CMakeLists.txt"
if [ -f "$PYBIND11_CMAKE" ]; then
    echo "Patching pybind11 CMakeLists.txt..."
    # Update the cmake_minimum_required to be compatible with newer CMake
    sed -i 's/cmake_minimum_required(VERSION [0-9.]*)/cmake_minimum_required(VERSION 3.5)/' "$PYBIND11_CMAKE"
    echo "Patch applied successfully"
else
    echo "Warning: pybind11 CMakeLists.txt not found, trying alternative location..."
    find . -name "CMakeLists.txt" -path "*/pybind11/*" | head -1 | while read f; do
        sed -i 's/cmake_minimum_required(VERSION [0-9.]*)/cmake_minimum_required(VERSION 3.5)/' "$f"
    done
fi

# Also fix the main dlib CMakeLists.txt if needed
DLIB_CMAKE="dlib/CMakeLists.txt"
if [ -f "$DLIB_CMAKE" ]; then
    echo "Checking main dlib CMakeLists.txt..."
    # Ensure it uses a compatible minimum version
    sed -i 's/CMAKE_MINIMUM_REQUIRED(VERSION [0-9.]*)/CMAKE_MINIMUM_REQUIRED(VERSION 3.10)/' "$DLIB_CMAKE" || true
fi

echo "Installing patched dlib..."
cd ..
python3 -m pip install --no-cache-dir --no-build-isolation ./dlib-* --global-option="build_ext" --global-option="-DDLIB_NO_GUI_SUPPORT=ON" --global-option="-DDLIB_USE_CUDA=OFF" 2>&1 || {
    # Try without global options (newer pip doesn't support them)
    echo "Trying installation without global options..."
    cd dlib-*
    python3 setup.py install --no GUI --no CUDA
}

# Cleanup
cd /
rm -rf "$TMPDIR"

echo "=== dlib installation complete ==="

