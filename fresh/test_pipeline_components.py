#!/usr/bin/env python3
"""
Test individual components of the AI Avatar Pipeline
"""

import os
import sys
import requests
import time
from pathlib import Path

def test_ollama():
    """Test Ollama connection and model availability"""
    print("🔍 Testing Ollama...")
    
    try:
        # Test connection
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code != 200:
            print("❌ Ollama is not running")
            print("   Start with: ollama serve")
            return False
        
        # Check available models
        models = response.json().get("models", [])
        print(f"✅ Ollama is running")
        print(f"📋 Available models:")
        for model in models:
            print(f"   - {model['name']}")
        
        # Check for Mistral
        mistral_models = [m for m in models if "mistral" in m["name"].lower()]
        if mistral_models:
            print(f"✅ Mistral model found: {mistral_models[0]['name']}")
            return True
        else:
            print("⚠️ No Mistral model found")
            print("   Install with: ollama pull mistral:7b")
            return False
            
    except Exception as e:
        print(f"❌ Ollama test failed: {e}")
        return False

def test_sadtalker():
    """Test SadTalker setup"""
    print("\n🔍 Testing SadTalker...")
    
    try:
        # Check if SadTalker directory exists
        if not os.path.exists("SadTalker"):
            print("❌ SadTalker directory not found")
            return False
        
        # Check for checkpoints
        checkpoint_path = "SadTalker/checkpoints"
        if not os.path.exists(checkpoint_path):
            print("❌ SadTalker checkpoints not found")
            print("   Download models first")
            return False
        
        # Check for source code
        src_path = "SadTalker/src"
        if not os.path.exists(src_path):
            print("❌ SadTalker source code not found")
            return False
        
        print("✅ SadTalker setup looks good")
        return True
        
    except Exception as e:
        print(f"❌ SadTalker test failed: {e}")
        return False

def test_wav2lip():
    """Test Wav2Lip setup"""
    print("\n🔍 Testing Wav2Lip...")
    
    try:
        # Check if Wav2Lip directory exists
        if not os.path.exists("Wav2Lip"):
            print("❌ Wav2Lip directory not found")
            return False
        
        # Check for checkpoints
        checkpoint_path = "Wav2Lip/checkpoints"
        if not os.path.exists(checkpoint_path):
            print("❌ Wav2Lip checkpoints not found")
            print("   Download models first")
            return False
        
        print("✅ Wav2Lip setup looks good")
        return True
        
    except Exception as e:
        print(f"❌ Wav2Lip test failed: {e}")
        return False

def test_avatar_assets():
    """Test avatar image assets"""
    print("\n🔍 Testing Avatar Assets...")
    
    try:
        # Check for avatar assets directory
        assets_dir = "avatar_assets"
        if not os.path.exists(assets_dir):
            print("⚠️ Avatar assets directory not found")
            print("   Creating directory...")
            os.makedirs(assets_dir, exist_ok=True)
        
        # Check for default avatar
        default_avatar = os.path.join(assets_dir, "default_avatar.png")
        if not os.path.exists(default_avatar):
            print("⚠️ Default avatar not found")
            print("   Please add a default avatar image to avatar_assets/default_avatar.png")
            return False
        
        print("✅ Avatar assets found")
        return True
        
    except Exception as e:
        print(f"❌ Avatar assets test failed: {e}")
        return False

def test_python_dependencies():
    """Test Python dependencies"""
    print("\n🔍 Testing Python Dependencies...")
    
    required_packages = [
        "torch",
        "torchvision", 
        "opencv-python",
        "numpy",
        "requests",
        "pathlib"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️ Missing packages: {', '.join(missing_packages)}")
        print("   Install with: pip install " + " ".join(missing_packages))
        return False
    
    print("✅ All required packages available")
    return True

def test_gpu():
    """Test GPU availability"""
    print("\n🔍 Testing GPU...")
    
    try:
        import torch
        
        if torch.cuda.is_available():
            gpu_count = torch.cuda.device_count()
            gpu_name = torch.cuda.get_device_name(0)
            print(f"✅ GPU available: {gpu_name}")
            print(f"   GPU count: {gpu_count}")
            return True
        else:
            print("⚠️ No GPU detected - will use CPU (slower)")
            return True
            
    except Exception as e:
        print(f"❌ GPU test failed: {e}")
        return False

def test_simple_ollama_generation():
    """Test simple text generation with Ollama"""
    print("\n🔍 Testing Ollama Text Generation...")
    
    try:
        # Find a Mistral model
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        models = response.json().get("models", [])
        mistral_models = [m for m in models if "mistral" in m["name"].lower()]
        
        if not mistral_models:
            print("❌ No Mistral model available for testing")
            return False
        
        model_name = mistral_models[0]["name"]
        
        # Test generation
        payload = {
            "model": model_name,
            "prompt": "Say hello in one sentence.",
            "stream": False
        }
        
        response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            generated_text = result.get("response", "")
            print(f"✅ Generation successful: {generated_text[:100]}...")
            return True
        else:
            print(f"❌ Generation failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Generation test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 AI Avatar Pipeline Component Tests")
    print("=" * 50)
    
    tests = [
        ("Ollama Connection", test_ollama),
        ("Python Dependencies", test_python_dependencies),
        ("GPU Availability", test_gpu),
        ("SadTalker Setup", test_sadtalker),
        ("Wav2Lip Setup", test_wav2lip),
        ("Avatar Assets", test_avatar_assets),
        ("Ollama Generation", test_simple_ollama_generation)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Ready to run the full pipeline.")
        print("   Run: python main_pipeline.py")
    else:
        print("⚠️ Some tests failed. Please fix the issues above before running the pipeline.")
    
    return passed == total

if __name__ == "__main__":
    main() 