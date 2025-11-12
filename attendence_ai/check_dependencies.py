#!/usr/bin/env python3
"""
Check for required dependencies to build dlib
"""
import subprocess
import shutil
import sys

def check_command(cmd, name):
    """Check if a command exists"""
    if shutil.which(cmd):
        try:
            result = subprocess.run([cmd, '--version'], capture_output=True, text=True, timeout=5)
            version = result.stdout.split('\n')[0] if result.stdout else 'unknown'
            print(f"✅ {name}: {version}")
            return True
        except:
            print(f"⚠️  {name}: found but version check failed")
            return True
    else:
        print(f"❌ {name}: NOT FOUND")
        return False

def check_library(lib_name):
    """Check if a library is installed"""
    try:
        result = subprocess.run(['pkg-config', '--exists', lib_name], 
                              capture_output=True, timeout=5)
        if result.returncode == 0:
            print(f"✅ {lib_name}: installed")
            return True
        else:
            print(f"❌ {lib_name}: NOT FOUND")
            return False
    except:
        # Try alternative check
        try:
            result = subprocess.run(['dpkg', '-l'], capture_output=True, text=True, timeout=5)
            if lib_name in result.stdout:
                print(f"✅ {lib_name}: installed (checked via dpkg)")
                return True
        except:
            pass
        print(f"⚠️  {lib_name}: cannot verify (may need: sudo apt install {lib_name})")
        return False

def main():
    print("=" * 60)
    print("dlib Dependency Checker")
    print("=" * 60)
    print()
    
    missing = []
    
    print("Build Tools:")
    print("-" * 60)
    if not check_command('g++', 'g++ compiler'):
        missing.append('build-essential')
    if not check_command('make', 'make'):
        missing.append('build-essential')
    if not check_command('cmake', 'CMake'):
        missing.append('cmake')
    if not check_command('pkg-config', 'pkg-config'):
        missing.append('pkg-config')
    
    print()
    print("Python Development:")
    print("-" * 60)
    try:
        import sysconfig
        include_dir = sysconfig.get_path('include')
        print(f"✅ Python headers: {include_dir}")
    except:
        print("❌ Python headers: NOT FOUND")
        missing.append('python3-dev')
    
    print()
    print("Math Libraries:")
    print("-" * 60)
    check_library('openblas')
    check_library('lapack')
    
    print()
    print("X11 Libraries:")
    print("-" * 60)
    check_library('x11')
    
    print()
    print("Python Packages:")
    print("-" * 60)
    try:
        import cmake
        print(f"✅ cmake (pip): {cmake.__version__}")
    except ImportError:
        print("❌ cmake (pip): NOT FOUND")
        print("   Install with: pip3 install cmake")
    
    try:
        import numpy
        print(f"✅ numpy: {numpy.__version__}")
    except ImportError:
        print("❌ numpy: NOT FOUND")
    
    print()
    print("=" * 60)
    if missing:
        print("❌ Missing dependencies detected!")
        print()
        print("Install missing system dependencies with:")
        print(f"  sudo apt update")
        print(f"  sudo apt install -y {' '.join(set(missing))}")
        if 'openblas' not in str(missing) and 'lapack' not in str(missing):
            print(f"  sudo apt install -y libopenblas-dev liblapack-dev")
        print(f"  sudo apt install -y libx11-dev libgtk-3-dev")
        print()
        return 1
    else:
        print("✅ All dependencies appear to be installed!")
        print()
        print("You can now try installing dlib:")
        print("  pip3 install dlib==19.24.2")
        print()
        return 0

if __name__ == '__main__':
    sys.exit(main())

