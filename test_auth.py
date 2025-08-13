#!/usr/bin/env python3
"""
Simple test script to verify authentication endpoints are working.
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1/auth"

def test_register():
    """Test user registration endpoint."""
    print("Testing user registration...")
    
    user_data = {
        "email": "test@example.com",
        "password": "testpassword123",
        "full_name": "Test User",
        "organization_name": "Test Organization"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/register", json=user_data)
        print(f"Register Response Status: {response.status_code}")
        print(f"Register Response Body: {response.text}")
        
        if response.status_code == 201:
            print("✅ Registration successful!")
            return response.json()
        else:
            print("❌ Registration failed!")
            return None
            
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return None

def test_login():
    """Test user login endpoint."""
    print("\nTesting user login...")
    
    login_data = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/login", json=login_data)
        print(f"Login Response Status: {response.status_code}")
        print(f"Login Response Body: {response.text}")
        
        if response.status_code == 200:
            print("✅ Login successful!")
            return response.json()
        else:
            print("❌ Login failed!")
            return None
            
    except Exception as e:
        print(f"❌ Login error: {e}")
        return None

def test_health():
    """Test health endpoint."""
    print("Testing health endpoint...")
    
    try:
        response = requests.get("http://localhost:8000/health")
        print(f"Health Response Status: {response.status_code}")
        print(f"Health Response Body: {response.text}")
        
        if response.status_code == 200:
            print("✅ Health check successful!")
            return True
        else:
            print("❌ Health check failed!")
            return False
            
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Authentication System Tests\n")
    
    # Test health first
    if not test_health():
        print("❌ Backend is not responding. Exiting.")
        exit(1)
    
    # Test registration
    user = test_register()
    
    # Test login
    login_result = test_login()
    
    print("\n🏁 Authentication tests completed!")
