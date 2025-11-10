#!/usr/bin/env python3
"""
Test script to verify all dependencies are installed and working
"""

import sys

def test_imports():
    """Test all required imports"""
    print("Testing imports...")
    
    try:
        from flask import Flask
        print("✓ Flask imported successfully")
    except ImportError as e:
        print(f"✗ Flask import failed: {e}")
        return False
    
    try:
        from flask_cors import CORS
        print("✓ Flask-CORS imported successfully")
    except ImportError as e:
        print(f"✗ Flask-CORS import failed: {e}")
        return False
    
    try:
        import pandas
        print("✓ Pandas imported successfully")
    except ImportError as e:
        print(f"✗ Pandas import failed: {e}")
        return False
    
    try:
        from dateutil import parser
        print("✓ python-dateutil imported successfully")
    except ImportError as e:
        print(f"✗ python-dateutil import failed: {e}")
        return False
    
    try:
        import requests
        print("✓ Requests imported successfully")
    except ImportError as e:
        print(f"✗ Requests import failed: {e}")
        return False
    
    return True

def test_pipeline_imports():
    """Test pipeline module imports"""
    print("\nTesting pipeline imports...")
    
    try:
        from etl_pipeline import DynamicETLPipeline
        print("✓ DynamicETLPipeline imported successfully")
    except ImportError as e:
        print(f"✗ DynamicETLPipeline import failed: {e}")
        return False
    
    try:
        from schema_inference import SchemaInferenceEngine
        print("✓ SchemaInferenceEngine imported successfully")
    except ImportError as e:
        print(f"✗ SchemaInferenceEngine import failed: {e}")
        return False
    
    try:
        from schema_evolution import SchemaEvolutionTracker
        print("✓ SchemaEvolutionTracker imported successfully")
    except ImportError as e:
        print(f"✗ SchemaEvolutionTracker import failed: {e}")
        return False
    
    try:
        from data_transformer import DataTransformer
        print("✓ DataTransformer imported successfully")
    except ImportError as e:
        print(f"✗ DataTransformer import failed: {e}")
        return False
    
    try:
        from storage import FlexibleStorage
        print("✓ FlexibleStorage imported successfully")
    except ImportError as e:
        print(f"✗ FlexibleStorage import failed: {e}")
        return False
    
    return True

def test_pipeline_initialization():
    """Test pipeline initialization"""
    print("\nTesting pipeline initialization...")
    
    try:
        from etl_pipeline import DynamicETLPipeline
        pipeline = DynamicETLPipeline(storage_path="data/")
        print("✓ Pipeline initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Pipeline initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_app_import():
    """Test app import"""
    print("\nTesting app import...")
    
    try:
        from app import app
        print("✓ Flask app imported successfully")
        return True
    except Exception as e:
        print(f"✗ Flask app import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("=" * 60)
    print("ETL Pipeline Setup Test")
    print("=" * 60)
    
    all_passed = True
    
    # Test dependencies
    if not test_imports():
        all_passed = False
    
    # Test pipeline modules
    if not test_pipeline_imports():
        all_passed = False
    
    # Test pipeline initialization
    if not test_pipeline_initialization():
        all_passed = False
    
    # Test app import
    if not test_app_import():
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All tests passed! Server is ready to run.")
        print("\nTo start the server, run:")
        print("  python3 run_server.py")
    else:
        print("✗ Some tests failed. Please check the errors above.")
        sys.exit(1)
    print("=" * 60)

if __name__ == "__main__":
    main()

