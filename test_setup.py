#!/usr/bin/env python3
"""
Quick test script to verify the project setup.
"""

import sys
import os
import json

def test_project_structure():
    """Test if all required files exist."""
    required_files = [
        'data/conversations.json',
        'train.py',
        'generate.py',
        'requirements.txt',
        'README.md',
        'evaluate.py',
        'web_interface.py'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print("❌ Missing files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    print("✅ All required files present")
    return True

def test_data_format():
    """Test if the conversation data is properly formatted."""
    try:
        with open('data/conversations.json', 'r') as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            print("❌ Data should be a list of conversations")
            return False
        
        required_keys = {'persona', 'conversation'}
        for i, item in enumerate(data):
            if not all(key in item for key in required_keys):
                print(f"❌ Item {i} missing required keys: {required_keys}")
                return False
        
        print(f"✅ Data format valid ({len(data)} conversation groups)")
        return True
        
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return False

def test_python_dependencies():
    """Test if key Python packages are available."""
    required_packages = ['torch', 'transformers', 'datasets']
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("⚠️  Missing Python packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("   Run: pip install -r requirements.txt")
        return False
    
    print("✅ Key Python packages available")
    return True

def main():
    print("🧪 Testing VR Medical Training Project Setup")
    print("=" * 45)
    
    tests = [
        ("Project Structure", test_project_structure),
        ("Data Format", test_data_format),
        ("Python Dependencies", test_python_dependencies)
    ]
    
    all_passed = True
    for test_name, test_func in tests:
        print(f"\n🔍 {test_name}:")
        if not test_func():
            all_passed = False
    
    print("\n" + "=" * 45)
    if all_passed:
        print("🎉 All tests passed! Project is ready.")
        print("\n🚀 Next steps:")
        print("   1. python train.py")
        print("   2. python generate.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
