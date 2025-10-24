#!/usr/bin/env python3
"""
SadTalker 2025 Setup Test Script
This script verifies that all dependencies are properly installed.
"""

import sys
import importlib
import subprocess
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    print("✓ Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"  Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"  Python {version.major}.{version.minor}.{version.micro} - ERROR: Need Python 3.8+")
        return False

def check_package(package_name, import_name=None):
    """Check if a package is installed."""
    if import_name is None:
        import_name = package_name
    
    try:
        module = importlib.import_module(import_name)
        version = getattr(module, '__version__', 'unknown')
        print(f"  {package_name} {version} - OK")
        return True
    except ImportError:
        print(f"  {package_name} - ERROR: Not installed")
        return False

def check_torch():
    """Check PyTorch installation and CUDA availability."""
    print("✓ Checking PyTorch...")
    try:
        import torch
        print(f"  PyTorch {torch.__version__} - OK")
        
        if torch.cuda.is_available():
            print(f"  CUDA available: {torch.cuda.get_device_name(0)} - OK")
            return True
        else:
            print("  CUDA not available - Using CPU mode")
            return True
    except ImportError:
        print("  PyTorch - ERROR: Not installed")
        return False

def check_ffmpeg():
    """Check if FFmpeg is available."""
    print("✓ Checking FFmpeg...")
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"  {version_line} - OK")
            return True
        else:
            print("  FFmpeg - ERROR: Not working properly")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("  FFmpeg - ERROR: Not found in PATH")
        return False

def check_sadtalker_files():
    """Check if SadTalker source files are present."""
    print("✓ Checking SadTalker files...")
    
    required_files = [
        'SadTalker/inference.py',
        'SadTalker/launcher.py',
        'SadTalker/src/',
        'SadTalker/checkpoints/',
    ]
    
    all_present = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"  {file_path} - OK")
        else:
            print(f"  {file_path} - ERROR: Not found")
            all_present = False
    
    return all_present

def check_models():
    """Check if model files are downloaded."""
    print("✓ Checking model files...")
    
    model_files = [
        'SadTalker/checkpoints/mapping_00109-model.pth.tar',
        'SadTalker/checkpoints/mapping_00229-model.pth.tar',
        'SadTalker/checkpoints/SadTalker_V0.0.2_256.safetensors',
        'SadTalker/checkpoints/SadTalker_V0.0.2_512.safetensors',
    ]
    
    all_present = True
    for model_file in model_files:
        if os.path.exists(model_file):
            size_mb = os.path.getsize(model_file) / (1024 * 1024)
            print(f"  {os.path.basename(model_file)} ({size_mb:.1f} MB) - OK")
        else:
            print(f"  {os.path.basename(model_file)} - ERROR: Not found")
            all_present = False
    
    return all_present

def main():
    """Run all checks."""
    print("=" * 50)
    print("SadTalker 2025 Setup Verification")
    print("=" * 50)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("PyTorch", check_torch),
        ("FFmpeg", check_ffmpeg),
        ("SadTalker Files", check_sadtalker_files),
        ("Model Files", check_models),
    ]
    
    print("✓ Checking core dependencies...")
    core_deps = [
        ("numpy", "numpy"),
        ("scipy", "scipy"),
        ("PIL", "PIL"),
        ("cv2", "cv2"),
        ("librosa", "librosa"),
        ("face_alignment", "face_alignment"),
        ("gradio", "gradio"),
    ]
    
    for package, import_name in core_deps:
        check_package(package, import_name)
    
    print()
    
    results = []
    for check_name, check_func in checks:
        print(f"\n{check_name}:")
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"  ERROR: {e}")
            results.append((check_name, False))
    
    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for check_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{check_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 All checks passed! SadTalker is ready to use.")
        print("\nTo start SadTalker:")
        print("  python SadTalker/launcher.py")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon solutions:")
        print("  1. Install missing packages: pip install -r requirements.txt")
        print("  2. Download models: bash SadTalker/scripts/download_models.sh")
        print("  3. Install FFmpeg: conda install ffmpeg")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 