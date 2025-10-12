"""
Test runner for Building Defect Detection POC
Run all tests with: python run_tests.py
"""
import sys
import pytest
from pathlib import Path

def main():
    """Run all tests"""
    # Add project root to path
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))
    
    print("=" * 70)
    print("Building Defect Detection POC - Test Suite")
    print("=" * 70)
    print()
    
    # Run pytest with verbose output
    args = [
        'tests/',
        '-v',
        '--tb=short',
        '--color=yes',
        '-W', 'ignore::DeprecationWarning'
    ]
    
    exit_code = pytest.main(args)
    
    print()
    print("=" * 70)
    if exit_code == 0:
        print("✅ All tests passed!")
    else:
        print(f"❌ Tests failed with exit code: {exit_code}")
    print("=" * 70)
    
    return exit_code

if __name__ == '__main__':
    sys.exit(main())
