"""Test that all modules can be imported correctly."""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def test_config_imports():
    """Test configuration module imports."""
    try:
        from src.config import ConfigManager
        print("✅ ConfigManager imported successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to import ConfigManager: {e}")
        return False


def test_core_imports():
    """Test core module imports."""
    try:
        from src.core import URLGenerator, FileParser
        from src.core.exceptions import (
            DownloadError, DataProcessingError, 
            ConfigurationError, DatabaseError
        )
        print("✅ Core modules imported successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to import core modules: {e}")
        return False


def test_service_imports():
    """Test service module imports."""
    try:
        from src.services import DownloadService, DatabaseService, GFSProcessor
        print("✅ Service modules imported successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to import service modules: {e}")
        return False


def test_model_imports():
    """Test model imports."""
    try:
        from model.gfs import GFS, Base
        print("✅ Model imported successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to import model: {e}")
        return False


def test_task_imports():
    """Test task module imports."""
    try:
        from celery_worker import app
        from tasks import process_file_task
        print("✅ Celery modules imported successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to import celery modules: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Testing Module Imports")
    print("=" * 60)
    
    results = []
    results.append(("Config", test_config_imports()))
    results.append(("Core", test_core_imports()))
    results.append(("Services", test_service_imports()))
    results.append(("Model", test_model_imports()))
    results.append(("Tasks", test_task_imports()))
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{name:15} {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All import tests passed!")
        sys.exit(0)
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        sys.exit(1)
