#!/usr/bin/env python3
"""
Fix dlib CMake compatibility issue and install it
"""
import os
import sys
import subprocess
import tempfile
import shutil
import tarfile
import urllib.request
import re

def download_dlib():
    """Download dlib source"""
    url = "https://github.com/davisking/dlib/archive/refs/tags/v19.24.2.tar.gz"
    print(f"Downloading dlib from {url}...")
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.tar.gz') as f:
        urllib.request.urlretrieve(url, f.name)
        return f.name

def extract_and_patch(dlib_tarball, work_dir):
    """Extract dlib and patch CMakeLists.txt files"""
    print("Extracting dlib source...")
    with tarfile.open(dlib_tarball, 'r:gz') as tar:
        tar.extractall(work_dir)
    
    # Find the extracted directory
    extracted_dir = None
    for item in os.listdir(work_dir):
        if item.startswith('dlib-'):
            extracted_dir = os.path.join(work_dir, item)
            break
    
    if not extracted_dir:
        raise Exception("Could not find extracted dlib directory")
    
    print(f"Found dlib source in: {extracted_dir}")
    
    # Patch pybind11 CMakeLists.txt
    pybind11_cmake = os.path.join(extracted_dir, 'dlib', 'external', 'pybind11', 'CMakeLists.txt')
    if os.path.exists(pybind11_cmake):
        print("Patching pybind11 CMakeLists.txt...")
        with open(pybind11_cmake, 'r') as f:
            content = f.read()
        
        # Replace the problematic cmake_minimum_required line
        # Old: cmake_minimum_required(VERSION ...)
        # New: cmake_minimum_required(VERSION 3.5...3.27)
        pattern = r'cmake_minimum_required\s*\(\s*VERSION\s+[0-9.]+\s*\)'
        replacement = 'cmake_minimum_required(VERSION 3.5...3.27)'
        
        new_content = re.sub(pattern, replacement, content)
        
        if new_content != content:
            with open(pybind11_cmake, 'w') as f:
                f.write(new_content)
            print("✅ Patched pybind11 CMakeLists.txt")
        else:
            print("⚠️  Could not find pattern to patch in pybind11 CMakeLists.txt")
    else:
        print(f"⚠️  pybind11 CMakeLists.txt not found at: {pybind11_cmake}")
    
    # Also check main dlib CMakeLists.txt
    dlib_cmake = os.path.join(extracted_dir, 'dlib', 'CMakeLists.txt')
    if os.path.exists(dlib_cmake):
        print("Checking main dlib CMakeLists.txt...")
        with open(dlib_cmake, 'r') as f:
            content = f.read()
        
        # Update to use range syntax if needed
        pattern = r'CMAKE_MINIMUM_REQUIRED\s*\(\s*VERSION\s+([0-9.]+)\s*\)'
        match = re.search(pattern, content)
        if match and float(match.group(1)) < 3.10:
            new_content = re.sub(pattern, r'CMAKE_MINIMUM_REQUIRED(VERSION 3.10...3.27)', content)
            with open(dlib_cmake, 'w') as f:
                f.write(new_content)
            print("✅ Updated main dlib CMakeLists.txt")
    
    return extracted_dir

def install_dlib(source_dir):
    """Install dlib from source"""
    print(f"Installing dlib from {source_dir}...")
    
    # Change to source directory
    os.chdir(source_dir)
    
    # Try installing with setup.py
    print("Running setup.py install...")
    try:
        # First try with setup.py directly
        subprocess.run([sys.executable, 'setup.py', 'install', '--no', '--no-dlib_use_cuda'], 
                      check=True)
        print("✅ dlib installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"⚠️  setup.py install failed: {e}")
        print("Trying pip install from source directory...")
        
        # Try pip install
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', '.', '--no-cache-dir'], 
                          check=True)
            print("✅ dlib installed successfully with pip!")
            return True
        except subprocess.CalledProcessError as e2:
            print(f"❌ pip install also failed: {e2}")
            return False

def main():
    print("=" * 60)
    print("dlib Installation with CMake Fix")
    print("=" * 60)
    print()
    
    work_dir = tempfile.mkdtemp()
    dlib_tarball = None
    
    try:
        # Download dlib
        dlib_tarball = download_dlib()
        
        # Extract and patch
        source_dir = extract_and_patch(dlib_tarball, work_dir)
        
        # Install
        if install_dlib(source_dir):
            print()
            print("=" * 60)
            print("✅ Installation complete!")
            print("=" * 60)
            print()
            print("Verify installation:")
            print("  python3 -c 'import dlib; print(dlib.__version__)'")
            return 0
        else:
            print()
            print("=" * 60)
            print("❌ Installation failed!")
            print("=" * 60)
            print()
            print("You may need to install system dependencies first:")
            print("  sudo apt install -y libopenblas-dev liblapack-dev")
            print("  sudo apt install -y libx11-dev libgtk-3-dev")
            return 1
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        # Cleanup
        if dlib_tarball and os.path.exists(dlib_tarball):
            os.unlink(dlib_tarball)
        if os.path.exists(work_dir):
            shutil.rmtree(work_dir)

if __name__ == '__main__':
    sys.exit(main())

