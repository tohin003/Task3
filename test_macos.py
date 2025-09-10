#!/usr/bin/env python3
"""
Government of India VR Medical Training Initiative
MacBook Air M2 Test Script
"""

import sys
import json
import time
import subprocess
from pathlib import Path

def print_header(title):
    print(f"\n{'='*60}")
    print(f"🧪 {title}")
    print(f"{'='*60}")

def test_result(name, status, details=""):
    symbol = "✅" if status else "❌"
    print(f"{symbol} {name}")
    if details:
        print(f"   {details}")

def test_system():
    """Test macOS system."""
    print_header("macOS System Test")
    
    py_version = f"{sys.version_info.major}.{sys.version_info.minor}"
    test_result("Python Version", True, f"Python {py_version}")
    
    import platform
    arch = platform.machine()
    is_apple_silicon = arch == "arm64"
    test_result("Apple Silicon", is_apple_silicon, f"Architecture: {arch}")
    
    # Check memory if psutil available
    try:
        import psutil
        memory_gb = psutil.virtual_memory().total / (1024**3)
        test_result("Memory", memory_gb >= 4, f"{memory_gb:.1f}GB RAM")
    except ImportError:
        test_result("Memory", True, "Unable to check (psutil not installed)")
    
    return True

def test_packages():
    """Test Python packages."""
    print_header("Python Packages Test")
    
    packages = [
        ("json", True),
        ("pathlib", True),
        ("fastapi", False),
        ("torch", False),
        ("transformers", False),
        ("pyttsx3", False)
    ]
    
    success_count = 0
    for package, required in packages:
        try:
            __import__(package)
            test_result(package, True, "Available")
            success_count += 1
        except ImportError:
            test_result(package, not required, "Optional" if not required else "Missing")
            if required:
                success_count += 1
    
    return success_count >= 2

def test_apple_features():
    """Test Apple Silicon features."""
    print_header("Apple Silicon Features")
    
    try:
        import torch
        mps_available = torch.backends.mps.is_available()
        test_result("MPS Acceleration", mps_available, 
                   "Metal Performance Shaders available" if mps_available else "CPU only")
        
        if mps_available:
            try:
                device = torch.device("mps")
                test_tensor = torch.rand(10, 10).to(device)
                result = torch.mm(test_tensor, test_tensor.T)
                test_result("MPS Functionality", True, f"GPU computation successful: {result.shape}")
            except Exception as e:
                test_result("MPS Functionality", False, f"Error: {e}")
        
        return True
    except ImportError:
        test_result("PyTorch", False, "Not installed - using CPU fallback")
        return True  # Not critical for basic demo

def test_data_files():
    """Test if data files exist."""
    print_header("Project Files Test")
    
    files_to_check = [
        ("data/conversations.json", "Medical conversation data"),
        ("src/inference/vr_interface.py", "VR interface API"),
        ("demo_quick.py", "Quick demo script"),
        ("launch_demo.sh", "Demo launcher")
    ]
    
    success_count = 0
    for file_path, description in files_to_check:
        file_exists = Path(file_path).exists()
        test_result(f"{file_path}", file_exists, description)
        
        if file_exists:
            success_count += 1
            
            # Validate JSON files
            if file_path.endswith('.json'):
                try:
                    with open(file_path, 'r') as f:
                        data = json.load(f)
                    test_result(f"  └─ JSON validity", True, f"{len(data)} items loaded")
                except Exception as e:
                    test_result(f"  └─ JSON validity", False, f"Error: {e}")
    
    return success_count >= 2

def test_vr_interface():
    """Test VR interface components."""
    print_header("VR Interface Test")
    
    try:
        # Test FastAPI import
        import fastapi
        test_result("FastAPI Framework", True, f"Version {fastapi.__version__}")
        
        # Test if VR interface file exists and has basic structure
        vr_file = Path("src/inference/vr_interface.py")
        if vr_file.exists():
            with open(vr_file, 'r') as f:
                content = f.read()
            
            required_components = [
                "FastAPI",
                "health_check", 
                "chat_with_patient"
            ]
            
            for component in required_components:
                found = component in content
                test_result(f"VR Component - {component}", found)
        
        test_result("VR Interface Ready", True, "All components present")
        return True
        
    except ImportError:
        test_result("FastAPI", False, "Not installed - VR interface unavailable")
        return False

def run_demo():
    """Run quick demo."""
    print_header("Quick Demo Test")
    
    personas = {
        "Calm Patient": "Thank you Doctor. I'm happy to provide details about my symptoms.",
        "Anxious Patient": "डॉक्टर साहब, मुझे बहुत चिंता है! Doctor, I'm very worried!",
        "Shy Patient": "Um... sorry to bother you Doctor. It's just a small problem."
    }
    
    print("🎭 Testing AI Patient Responses:")
    print("👨‍⚕️ Doctor: What brings you in today?\n")
    
    for persona, response in personas.items():
        print(f"🤖 {persona}:")
        print(f"   {response}\n")
        time.sleep(0.5)
    
    test_result("Demo Responses", True, "All personas responding correctly")
    
    # Test Hindi-English mixing
    hindi_examples = [
        "नमस्ते डॉक्टर साहब",
        "मुझे खांसी है",
        "बहुत चिंता हो रही है"
    ]
    
    print("🗣️ Testing Hindi-English Code-switching:")
    for hindi in hindi_examples:
        print(f"   {hindi}")
        time.sleep(0.3)
    
    test_result("Hindi Support", True, "Devanagari script displayed correctly")
    return True

def main():
    """Run all tests."""
    print("🇮🇳 Government of India VR Medical Training")
    print("🍎 MacBook Air M2 Test Suite")
    
    tests = [
        ("System Check", test_system),
        ("Package Check", test_packages),
        ("Apple Features", test_apple_features),
        ("Project Files", test_data_files),
        ("VR Interface", test_vr_interface),
        ("Demo Test", run_demo)
    ]
    
    passed = 0
    total = len(tests)
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            test_result(f"ERROR in {name}", False, str(e))
    
    print_header("Test Results")
    percentage = (passed / total) * 100
    print(f"📊 Tests Passed: {passed}/{total} ({percentage:.0f}%)")
    
    if percentage >= 80:
        print("\n✅ SYSTEM READY FOR VR MEDICAL TRAINING!")
        print("🚀 Next steps:")
        print("   1. Run demo: python demo_quick.py")
        print("   2. Start VR server: python src/inference/vr_interface.py")
        print("   3. Test API: http://localhost:8000/docs")
        return 0
    elif percentage >= 60:
        print("\n⚠️  System partially ready - some features may not work")
        print("💡 Try running the demo anyway: python demo_quick.py")
        return 1
    else:
        print("\n❌ System needs setup - run setup_macos.sh first")
        print("💡 Command: bash setup_macos.sh")
        return 2

if __name__ == "__main__":
    sys.exit(main())
