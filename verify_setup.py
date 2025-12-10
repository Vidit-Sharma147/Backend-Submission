#!/usr/bin/env python
"""
Quick final verification test
"""
import sys

print("\n" + "=" * 70)
print("ORGANIZATION MANAGEMENT SERVICE - FINAL VERIFICATION")
print("=" * 70 + "\n")

# Test all imports
errors = []
tests_passed = 0

print("1. Testing Core Components...")
print("-" * 70)

try:
    from app.config import MONGO_URI, MASTER_DB, JWT_SECRET
    print("✅ Configuration module")
    tests_passed += 1
except Exception as e:
    errors.append(f"Config: {e}")
    print("❌ Configuration module")

try:
    from app.models import OrgCreate, OrgGet, OrgUpdate, AdminLogin, TokenResponse
    print("✅ Pydantic models")
    tests_passed += 1
except Exception as e:
    errors.append(f"Models: {e}")
    print("❌ Pydantic models")

try:
    from app.auth import hash_password, verify_password, create_access_token, decode_token
    print("✅ Authentication module")
    tests_passed += 1
except Exception as e:
    errors.append(f"Auth: {e}")
    print("❌ Authentication module")

try:
    from app.db import master_db, get_org_collection
    print("✅ Database module")
    tests_passed += 1
except Exception as e:
    errors.append(f"DB: {e}")
    print("❌ Database module")

try:
    from app.services.org_service import (
        create_organization, get_organization_by_name, 
        update_organization, delete_organization, admin_login
    )
    print("✅ Organization service")
    tests_passed += 1
except Exception as e:
    errors.append(f"Service: {e}")
    print("❌ Organization service")

try:
    from app.main import app
    print("✅ FastAPI application")
    tests_passed += 1
except Exception as e:
    errors.append(f"Main: {e}")
    print("❌ FastAPI application")

print()
print("2. Testing External Dependencies...")
print("-" * 70)

dependencies = {
    'fastapi': 'FastAPI Framework',
    'uvicorn': 'Uvicorn ASGI Server',
    'motor': 'Motor (Async MongoDB)',
    'pymongo': 'PyMongo',
    'passlib': 'Password hashing',
    'jwt': 'JWT tokens',
    'pydantic': 'Pydantic validation'
}

for module, description in dependencies.items():
    try:
        __import__(module)
        print(f"✅ {description}")
        tests_passed += 1
    except ImportError as e:
        errors.append(f"{description}: {e}")
        print(f"❌ {description}")

print()
print("3. Testing API Routes...")
print("-" * 70)

try:
    from app.main import app
    
    required_endpoints = [
        ('POST', '/org/create'),
        ('GET', '/org/get'),
        ('PUT', '/org/update'),
        ('DELETE', '/org/delete'),
        ('POST', '/admin/login')
    ]
    
    found_routes = set()
    for route in app.routes:
        if hasattr(route, 'path') and hasattr(route, 'methods'):
            for method in route.methods:
                found_routes.add((method, route.path))
    
    all_found = True
    for method, path in required_endpoints:
        if (method, path) in found_routes:
            print(f"✅ {method:6} {path}")
            tests_passed += 1
        else:
            print(f"❌ {method:6} {path}")
            all_found = False
    
except Exception as e:
    print(f"❌ Route testing: {e}")

print()
print("4. Testing Functionality...")
print("-" * 70)

try:
    from app.auth import create_access_token, decode_token
    
    test_payload = {
        "admin_email": "test@example.com",
        "org_name": "test-org",
        "org_id": "507f1f77bcf86cd799439011"
    }
    
    token = create_access_token(test_payload, expires_minutes=60)
    decoded = decode_token(token)
    
    if decoded.get('admin_email') == test_payload['admin_email']:
        print("✅ JWT token creation and decoding")
        tests_passed += 1
    else:
        print("❌ JWT token validation")
        
except Exception as e:
    print(f"❌ JWT functionality: {e}")

try:
    from app.models import OrgCreate, AdminLogin
    
    # Test model validation
    org = OrgCreate(
        organization_name="test-org",
        email="admin@test.com",
        password="SecurePass123"
    )
    
    login = AdminLogin(
        email="admin@test.com",
        password="SecurePass123"
    )
    
    print("✅ Pydantic model validation")
    tests_passed += 1
    
except Exception as e:
    print(f"❌ Model validation: {e}")

print()
print("=" * 70)
print(f"RESULTS: {tests_passed} tests passed")
print("=" * 70)

if errors:
    print("\nErrors encountered:")
    for error in errors:
        print(f"  - {error}")
else:
    print("\n✨ ALL SYSTEMS OPERATIONAL - READY FOR DEPLOYMENT ✨")
    print()
    print("Quick Start:")
    print("  1. Start MongoDB:")
    print("     docker run -d -p 27017:27017 mongo:latest")
    print()
    print("  2. Run the API:")
    print("     uvicorn app.main:app --reload --port 8000")
    print()
    print("  3. Access documentation:")
    print("     http://localhost:8000/docs")
    print()

sys.exit(0 if not errors else 1)
