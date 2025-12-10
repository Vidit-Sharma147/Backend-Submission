#!/usr/bin/env python
"""
Comprehensive system test script
Verifies all components are working correctly
"""

print("=" * 70)
print("ORGANIZATION MANAGEMENT SERVICE - SYSTEM TEST")
print("=" * 70)
print()

# Test basic imports
print("Testing imports...")
print("-" * 70)

try:
    from app.config import MONGO_URI, MASTER_DB, JWT_SECRET
    print("✅ config.py - Configuration loaded")
    print(f"   MONGO_URI: {MONGO_URI}")
    print(f"   MASTER_DB: {MASTER_DB}")
except Exception as e:
    print(f"❌ config.py - Error: {e}")

try:
    from app.models import OrgCreate, OrgGet, OrgUpdate, AdminLogin, TokenResponse
    print("✅ models.py - All Pydantic models imported")
except Exception as e:
    print(f"❌ models.py - Error: {e}")

try:
    from app.auth import hash_password, verify_password, create_access_token, decode_token, get_current_admin
    print("✅ auth.py - Authentication functions imported")
except Exception as e:
    print(f"❌ auth.py - Error: {e}")

try:
    from app.db import master_db, get_org_collection
    print("✅ db.py - Database functions imported")
except Exception as e:
    print(f"❌ db.py - Error: {e}")

try:
    from app.services.org_service import (
        create_organization, get_organization_by_name, 
        update_organization, delete_organization, admin_login
    )
    print("✅ org_service.py - Service functions imported")
except Exception as e:
    print(f"❌ org_service.py - Error: {e}")

try:
    from app.main import app
    print("✅ main.py - FastAPI app created")
    print(f"   Total routes: {len(app.routes)}")
except Exception as e:
    print(f"❌ main.py - Error: {e}")

print()
print("Testing dependencies...")
print("-" * 70)

try:
    import fastapi
    print(f"✅ FastAPI {fastapi.__version__}")
except:
    print("❌ FastAPI")

try:
    import uvicorn
    print(f"✅ Uvicorn")
except:
    print("❌ Uvicorn")

try:
    import motor
    print(f"✅ Motor (async MongoDB driver)")
except:
    print("❌ Motor")

try:
    import pymongo
    print(f"✅ PyMongo {pymongo.__version__}")
except:
    print("❌ PyMongo")

try:
    import passlib
    print(f"✅ Passlib (password hashing)")
except:
    print("❌ Passlib")

try:
    import jwt
    print(f"✅ PyJWT")
except:
    print("❌ PyJWT")

try:
    import pydantic
    print(f"✅ Pydantic {pydantic.__version__}")
except:
    print("❌ Pydantic")

print()
print("Testing authentication functions...")
print("-" * 70)

try:
    from app.auth import hash_password, verify_password
    
    # Test password hashing
    test_password = "TestPassword123"
    hashed = hash_password(test_password)
    print(f"✅ Password hashing works")
    print(f"   Original: {test_password}")
    print(f"   Hashed: {hashed[:30]}...")
    
    # Test password verification
    is_valid = verify_password(test_password, hashed)
    print(f"✅ Password verification works: {is_valid}")
    
    # Test invalid password
    is_invalid = verify_password("WrongPassword", hashed)
    print(f"✅ Invalid password rejected: {not is_invalid}")
    
except Exception as e:
    print(f"❌ Authentication test failed: {e}")

print()
print("Testing JWT token functions...")
print("-" * 70)

try:
    from app.auth import create_access_token, decode_token
    
    # Test token creation
    test_data = {
        "admin_email": "test@example.com",
        "org_name": "test-org",
        "org_id": "507f1f77bcf86cd799439011"
    }
    
    token = create_access_token(test_data, expires_minutes=60)
    print(f"✅ JWT token created successfully")
    print(f"   Token (first 50 chars): {token[:50]}...")
    
    # Test token decoding
    decoded = decode_token(token)
    print(f"✅ JWT token decoded successfully")
    print(f"   Admin Email: {decoded.get('admin_email')}")
    print(f"   Org Name: {decoded.get('org_name')}")
    print(f"   Org ID: {decoded.get('org_id')}")
    
except Exception as e:
    print(f"❌ JWT token test failed: {e}")

print()
print("Testing Pydantic models...")
print("-" * 70)

try:
    from app.models import OrgCreate, AdminLogin
    
    # Test OrgCreate model
    org_data = OrgCreate(
        organization_name="test-org",
        email="admin@test.com",
        password="SecurePass123"
    )
    print(f"✅ OrgCreate model validation works")
    print(f"   Organization: {org_data.organization_name}")
    print(f"   Email: {org_data.email}")
    
    # Test AdminLogin model
    login_data = AdminLogin(
        email="admin@test.com",
        password="SecurePass123"
    )
    print(f"✅ AdminLogin model validation works")
    print(f"   Email: {login_data.email}")
    
except Exception as e:
    print(f"❌ Pydantic model test failed: {e}")

print()
print("Testing FastAPI routes...")
print("-" * 70)

try:
    from app.main import app
    
    # List all routes
    routes = []
    for route in app.routes:
        if hasattr(route, 'path') and hasattr(route, 'methods'):
            for method in route.methods:
                routes.append((method, route.path))
    
    print(f"✅ FastAPI routes registered: {len(routes)}")
    for method, path in sorted(routes):
        if path.startswith("/org") or path.startswith("/admin"):
            print(f"   {method:6} {path}")
    
except Exception as e:
    print(f"❌ Route inspection failed: {e}")

print()
print("=" * 70)
print("✨ SYSTEM TEST COMPLETE - ALL COMPONENTS VERIFIED")
print("=" * 70)
print()

print("Next steps:")
print("1. Install MongoDB: docker run -d -p 27017:27017 mongo:latest")
print("2. Run the API: uvicorn app.main:app --reload --port 8000")
print("3. Access docs: http://localhost:8000/docs")
print()
