"""
Diagnostic tool for Fyers API test suite
Helps troubleshoot common issues
"""

import os
import sys
import json
from datetime import datetime

def print_header(title):
    """Print formatted header"""
    print("\n" + "="*80)
    print(f" {title}")
    print("="*80)

def print_check(passed, message):
    """Print check result"""
    status = "✅" if passed else "❌"
    print(f"{status} {message}")
    return passed

def diagnose_environment():
    """Check Python environment"""
    print_header("1. Python Environment")
    
    all_good = True
    
    # Python version
    version = sys.version_info
    all_good &= print_check(
        version >= (3, 8),
        f"Python {version.major}.{version.minor}.{version.micro} (need 3.8+)"
    )
    
    # Working directory
    cwd = os.getcwd()
    print(f"   Current directory: {cwd}")
    
    # Script location
    script_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"   Script directory: {script_dir}")
    
    return all_good

def diagnose_packages():
    """Check required packages"""
    print_header("2. Required Packages")
    
    all_good = True
    packages = [
        ('fyers_apiv3', 'Fyers API client'),
        ('dotenv', 'Environment variables'),
        ('requests', 'HTTP requests'),
        ('pandas', 'Data processing'),
    ]
    
    for package, description in packages:
        try:
            __import__(package)
            all_good &= print_check(True, f"{description} ({package})")
        except ImportError:
            all_good &= print_check(False, f"{description} ({package}) - NOT INSTALLED")
    
    if not all_good:
        print("\n   Fix: pip install -r requirements.txt")
    
    return all_good

def diagnose_credentials():
    """Check credentials"""
    print_header("3. Fyers Credentials")
    
    all_good = True
    
    # Check .env file
    env_exists = os.path.exists('.env')
    all_good &= print_check(env_exists, ".env file exists")
    
    if not env_exists:
        print("   Fix: Copy .env.example to .env and fill in credentials")
        print("   Then restart Python")
        return False
    
    # Check environment variables
    app_id = os.getenv('FYERS_APP_ID')
    token = os.getenv('FYERS_ACCESS_TOKEN')
    
    all_good &= print_check(
        app_id is not None,
        f"FYERS_APP_ID: {'Set' if app_id else 'Not set'}"
    )
    
    all_good &= print_check(
        token is not None,
        f"FYERS_ACCESS_TOKEN: {'Set' if token else 'Not set'}"
    )
    
    # Check credential format
    if app_id:
        all_good &= print_check(
            len(app_id) > 5,
            f"App ID format looks valid ({len(app_id)} chars)"
        )
    
    if token:
        all_good &= print_check(
            len(token) > 10,
            f"Access token format looks valid ({len(token)} chars)"
        )
    
    if not all_good:
        print("\n   Fix: Check .env file format:")
        print("   FYERS_APP_ID=your_app_id")
        print("   FYERS_ACCESS_TOKEN=your_token")
    
    return all_good

def diagnose_files():
    """Check project files"""
    print_header("4. Project Files")
    
    all_good = True
    files = [
        ('fyers_client.py', 'Fyers API client'),
        ('test_fyers_api.py', 'Test suite'),
        ('utils.py', 'Utility functions'),
        ('requirements.txt', 'Dependencies'),
        ('.env.example', 'Credential template'),
        ('README.md', 'Documentation'),
    ]
    
    for filename, description in files:
        exists = os.path.exists(filename)
        all_good &= print_check(exists, f"{description} ({filename})")
    
    return all_good

def diagnose_network():
    """Check network connectivity"""
    print_header("5. Network Connectivity")
    
    try:
        import requests
        
        print("Testing connection to Fyers API...")
        
        response = requests.get(
            "https://api-t2.fyers.in/api/v3/market-status/",
            timeout=5,
            headers={"Authorization": "Bearer test"}
        )
        
        # Even with invalid token, we should get a response
        all_good = print_check(
            response.status_code in [200, 401, 403],
            f"Fyers API reachable (HTTP {response.status_code})"
        )
        
        return all_good
    
    except requests.exceptions.Timeout:
        print_check(False, "Connection timeout - Fyers API unreachable")
        return False
    except requests.exceptions.ConnectionError:
        print_check(False, "Connection error - Check internet connection")
        return False
    except Exception as e:
        print_check(False, f"Network error: {e}")
        return False

def diagnose_api_connection():
    """Test actual API connection"""
    print_header("6. Fyers API Connection")
    
    try:
        from fyers_client import get_fyers_client
        
        print("Attempting to connect to Fyers API...")
        
        client = get_fyers_client()
        is_valid = client.validate_connection()
        
        return is_valid
    
    except ValueError as e:
        print_check(False, f"Credentials error: {e}")
        return False
    except Exception as e:
        print_check(False, f"Connection failed: {e}")
        return False

def diagnose_test_results():
    """Check test results"""
    print_header("7. Test Results")
    
    if not os.path.exists('test_results'):
        print("   test_results/ directory not found")
        print("   Run: python test_fyers_api.py")
        return False
    
    files = os.listdir('test_results')
    
    if not files:
        print("   test_results/ is empty")
        return False
    
    print(f"   Found {len(files)} result files:")
    
    for filename in files:
        filepath = f"test_results/{filename}"
        size = os.path.getsize(filepath)
        print(f"     - {filename} ({size:,} bytes)")
    
    return len(files) > 0

def print_summary(results):
    """Print diagnostic summary"""
    print_header("DIAGNOSTIC SUMMARY")
    
    checks = [
        ("Python Environment", results['environment']),
        ("Required Packages", results['packages']),
        ("Fyers Credentials", results['credentials']),
        ("Project Files", results['files']),
        ("Network Connectivity", results['network']),
        ("API Connection", results['api']),
    ]
    
    all_passed = True
    
    print()
    for check_name, passed in checks:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{check_name:<25} {status}")
        all_passed &= passed
    
    print()
    
    if all_passed:
        print("🎉 All checks passed! Your setup is ready.")
        print("\n   Run: python test_fyers_api.py")
    else:
        print("⚠️  Some checks failed. See above for fixes.")
    
    return all_passed

def main():
    """Run all diagnostics"""
    print("\n")
    print("╔" + "="*78 + "╗")
    print("║" + " "*20 + "FYERS API TEST SUITE - DIAGNOSTICS" + " "*24 + "║")
    print("╚" + "="*78 + "╝")
    
    results = {
        'environment': diagnose_environment(),
        'packages': diagnose_packages(),
        'credentials': diagnose_credentials(),
        'files': diagnose_files(),
        'network': diagnose_network(),
        'api': diagnose_api_connection(),
    }
    
    all_passed = print_summary(results)
    
    # Recommendations
    print("\n📋 NEXT STEPS:")
    
    if results['packages']:
        if results['credentials'] and results['api']:
            print("   1. ✅ Setup complete!")
            print("   2. Run: python test_fyers_api.py")
            print("   3. Check test_results/ for output")
        elif results['credentials']:
            print("   1. ⚠️  API connection failed")
            print("   2. Verify credentials in .env")
            print("   3. Check if Fyers API is accessible")
            print("   4. Try again: python diagnose.py")
        else:
            print("   1. Create .env file from .env.example")
            print("   2. Add Fyers credentials")
            print("   3. Run: python diagnose.py")
    else:
        print("   1. Install dependencies: pip install -r requirements.txt")
        print("   2. Run: python diagnose.py")
    
    print("\n" + "="*80 + "\n")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    exit(main())
