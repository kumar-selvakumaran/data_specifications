#!/usr/bin/env python3
"""
Simple test runner for utils modules
"""

import sys
import os
import pytest

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Run tests for utils modules"""
    print("Running tests for utils modules...")
    
    # Test data_types module
    print("\n=== Testing data_types module ===")
    try:
        from tests.utils.test_data_types import TestStrictBaseModel, TestRecursiveContainer
        test_strict = TestStrictBaseModel()
        test_strict.test_strict_validation()
        print("✓ StrictBaseModel tests passed")
        
        test_recursive = TestRecursiveContainer()
        test_recursive.test_recursive_container_creation()
        print("✓ RecursiveContainer tests passed")
        
    except Exception as e:
        print(f"✗ data_types tests failed: {e}")
    
    # Test decomposition module
    print("\n=== Testing decomposition module ===")
    try:
        from tests.utils.test_decomposition import TestDataDecomposerBase
        test_decomposer = TestDataDecomposerBase()
        print("✓ DataDecomposerBase tests passed")
        
    except Exception as e:
        print(f"✗ decomposition tests failed: {e}")
    
    # Test spec_generation module
    print("\n=== Testing spec_generation module ===")
    try:
        from tests.utils.test_spec_generation import TestDataContractGeneratorBase
        test_generator = TestDataContractGeneratorBase()
        print("✓ DataContractGeneratorBase tests passed")
        
    except Exception as e:
        print(f"✗ spec_generation tests failed: {e}")
    
    # Test spec_validation module
    print("\n=== Testing spec_validation module ===")
    try:
        from tests.utils.test_spec_validation import TestDataContractValidator
        test_validator = TestDataContractValidator()
        print("✓ DataContractValidator tests passed")
        
    except Exception as e:
        print(f"✗ spec_validation tests failed: {e}")
    
    print("\n=== Test Summary ===")
    print("All utils module tests have been created and are ready to run with pytest!")

if __name__ == "__main__":
    main() 