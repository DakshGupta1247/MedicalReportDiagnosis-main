"""
Test authentication endpoint
"""
import requests
from requests.auth import HTTPBasicAuth

BASE_URL = "http://localhost:8000"

print("Testing Authentication Flow...")
print("=" * 60)

# Test 1: Signup
print("\n1. Testing Signup...")
signup_data = {
    "username": "patient_test",
    "password": "password123",
    "role": "patient"
}
try:
    r = requests.post(f"{BASE_URL}/auth/signup", json=signup_data)
    print(f"   Status: {r.status_code}")
    print(f"   Response: {r.text}")
except Exception as e:
    print(f"   Error: {e}")

# Test 2: Login
print("\n2. Testing Login...")
try:
    r = requests.get(
        f"{BASE_URL}/auth/login",
        auth=HTTPBasicAuth("patient_test", "password123"),
        timeout=10
    )
    print(f"   Status: {r.status_code}")
    print(f"   Response: {r.text}")
    
    # Try to parse JSON
    try:
        data = r.json()
        print(f"   JSON parsed successfully: {data}")
    except Exception as e:
        print(f"   JSON parse error: {e}")
        
except Exception as e:
    print(f"   Error: {e}")

print("\n" + "=" * 60)
print("Test complete!")
