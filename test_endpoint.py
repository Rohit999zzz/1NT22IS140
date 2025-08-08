#!/usr/bin/env python3
"""
Simple test script to verify the HackRX API endpoint is working correctly.
This demonstrates the complete functionality with LangChain and Gemini 1.5 Flash.
"""

import requests
import json
import time

# Configuration
API_BASE_URL = "http://localhost:5000"
BEARER_TOKEN = "65f486cdf26261cd0f81a72ef46050c0c6c1f5d1beb9bd68a32cb1cb1625ff1c"

# Test document URL and questions from the problem statement
TEST_REQUEST = {
    "documents": "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D",
    "questions": [
        "What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?",
        "What is the waiting period for pre-existing diseases (PED) to be covered?",
        "Does this policy cover maternity expenses, and what are the conditions?"
    ]
}

def test_health_endpoints():
    """Test all health check endpoints."""
    print("🔍 Testing health endpoints...")
    
    endpoints = [
        "/",
        "/health", 
        "/api/v1/hackrx/health"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{API_BASE_URL}{endpoint}")
            print(f"✅ {endpoint}: {response.status_code} - {response.json()}")
        except Exception as e:
            print(f"❌ {endpoint}: Error - {e}")

def test_main_endpoint():
    """Test the main HackRX run endpoint."""
    print("\n🚀 Testing main /hackrx/run endpoint...")
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {BEARER_TOKEN}"
    }
    
    try:
        start_time = time.time()
        response = requests.post(
            f"{API_BASE_URL}/api/v1/hackrx/run",
            headers=headers,
            json=TEST_REQUEST,
            timeout=120  # 2 minute timeout
        )
        processing_time = time.time() - start_time
        
        print(f"📊 Response Status: {response.status_code}")
        print(f"⏱️  Processing Time: {processing_time:.2f} seconds")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success! Received {len(result.get('answers', []))} answers")
            
            for i, answer in enumerate(result.get('answers', []), 1):
                print(f"\n📝 Answer {i}:")
                print(f"   {answer[:200]}..." if len(answer) > 200 else f"   {answer}")
                
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.Timeout:
        print("⏱️ Request timed out after 2 minutes")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_authentication():
    """Test authentication with invalid token."""
    print("\n🔐 Testing authentication...")
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer invalid_token"
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/v1/hackrx/run",
            headers=headers,
            json={"documents": "test", "questions": ["test"]},
            timeout=10
        )
        
        if response.status_code == 401:
            print("✅ Authentication working correctly - unauthorized access denied")
        else:
            print(f"❌ Authentication issue - got status {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error testing authentication: {e}")

def main():
    """Run all tests."""
    print("🧪 HackRX API Test Suite")
    print("=" * 50)
    
    # Test health endpoints
    test_health_endpoints()
    
    # Test authentication
    test_authentication()
    
    # Test main functionality
    test_main_endpoint()
    
    print("\n" + "=" * 50)
    print("✨ Test suite completed!")

if __name__ == "__main__":
    main()