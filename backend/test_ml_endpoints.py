"""Test ML endpoints"""
import requests
import json

API_BASE = "http://localhost:8000"

print("Testing ML endpoints...\n")

# Test 1: Model Stats
print("1. Testing /api/ml/model-stats")
try:
    response = requests.get(f"{API_BASE}/api/ml/model-stats")
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
    else:
        print(f"   Error: {response.text}")
except Exception as e:
    print(f"   Exception: {e}")

print("\n" + "="*50 + "\n")

# Test 2: Insights
print("2. Testing /api/ml/insights")
try:
    response = requests.get(f"{API_BASE}/api/ml/insights")
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
    else:
        print(f"   Error: {response.text}")
except Exception as e:
    print(f"   Exception: {e}")

print("\n" + "="*50 + "\n")

# Test 3: Recommendations
print("3. Testing /api/ml/recommendations")
try:
    response = requests.get(f"{API_BASE}/api/ml/recommendations?limit=5")
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   Response: Found {len(data.get('recommendations', []))} recommendations")
        if data.get('recommendations'):
            print(f"   Sample: {json.dumps(data['recommendations'][0], indent=2)}")
    else:
        print(f"   Error: {response.text}")
except Exception as e:
    print(f"   Exception: {e}")
