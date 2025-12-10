# DEVELOPER_GUIDE.md

## Developer Guide - Organization Management Service

A comprehensive guide for developers working with or extending the Organization Management Service.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Getting Started](#getting-started)
3. [Code Structure](#code-structure)
4. [Adding New Features](#adding-new-features)
5. [Testing](#testing)
6. [Debugging](#debugging)
7. [Performance Optimization](#performance-optimization)
8. [Deployment](#deployment)
9. [Troubleshooting](#troubleshooting)
10. [Common Tasks](#common-tasks)

---

## Project Overview

### Technology Stack
- **Framework**: FastAPI (async Python web framework)
- **Database**: MongoDB with Motor async driver
- **Authentication**: JWT tokens + Bcrypt password hashing
- **Validation**: Pydantic models
- **Testing**: Pytest + pytest-asyncio
- **Deployment**: Docker + Docker Compose

### Key Principles
1. **Async-First**: All I/O operations are async
2. **Clean Architecture**: Clear separation of concerns
3. **Type Safety**: Full type hints throughout
4. **Security**: Best practices for auth/passwords
5. **Scalability**: Ready for horizontal scaling

---

## Getting Started

### Local Development Setup

```bash
# 1. Clone repository
git clone <repository-url>
cd rag

# 2. Create virtual environment (Windows)
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start MongoDB
docker run -d -p 27017:27017 --name mongodb mongo:latest

# 5. Set environment variables (optional, defaults provided)
# Copy .env.example to .env and modify as needed
cp .env.example .env

# 6. Run application
uvicorn app.main:app --reload --port 8000

# 7. Access API documentation
# Open http://localhost:8000/docs in browser
```

### Docker Development Setup

```bash
# Single command setup
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f api

# Stop all services
docker-compose down
```

---

## Code Structure

### Directory Layout

```
app/
├── __init__.py                 # Package initialization
├── main.py                     # FastAPI app factory
├── config.py                   # Configuration management
├── db.py                       # Database connection
├── models.py                   # Pydantic models
├── auth.py                     # Authentication logic
├── routes.py                   # API endpoints
└── services/
    ├── __init__.py
    └── org_service.py          # Business logic
```

### Module Responsibilities

#### `config.py`
```python
# Environment variable management
MONGO_URI          # MongoDB connection string
MASTER_DB          # Master database name
JWT_SECRET         # Secret for JWT signing
JWT_ALGORITHM      # JWT algorithm (HS256)
ACCESS_TOKEN_EXPIRES_MINUTES  # Token expiry
```

#### `db.py`
```python
# Database setup
client             # MongoDB client
master_db          # Master database instance
get_org_collection(name)  # Get organization collection
```

#### `models.py`
```python
# Pydantic request/response models
OrgCreate          # POST /org/create request
OrgGet             # GET /org/get request
OrgUpdate          # PUT /org/update request
AdminLogin         # POST /admin/login request
TokenResponse      # Login response
```

#### `auth.py`
```python
# Authentication and security
hash_password()           # Bcrypt password hashing
verify_password()         # Verify hashed password
create_access_token()     # Create JWT token
decode_token()            # Decode JWT token
get_current_admin()       # Dependency for protected routes
```

#### `routes.py`
```python
# API endpoint definitions
@router.post("/org/create")
@router.get("/org/get")
@router.put("/org/update")
@router.delete("/org/delete")
@router.post("/admin/login")
```

#### `services/org_service.py`
```python
# Business logic layer
create_organization()       # Create org with collection
get_organization_by_name()  # Retrieve org metadata
update_organization()       # Update org details
delete_organization()       # Delete org and collection
admin_login()              # Authenticate and return token
```

---

## Adding New Features

### Example: Add User Management to Organization

#### 1. Define Data Model

```python
# In models.py
class UserCreate(BaseModel):
    first_name: str = Field(..., min_length=1)
    last_name: str = Field(..., min_length=1)
    email: str
    role: str = Field(default="member", regex="^(admin|manager|member)$")

class UserResponse(BaseModel):
    _id: str
    first_name: str
    last_name: str
    email: str
    role: str
    created_at: datetime
```

#### 2. Create Service Methods

```python
# In services/org_service.py
async def create_user_in_org(
    org_name: str,
    user_data: UserCreate
):
    """Create user in organization's collection"""
    org = await get_organization_by_name(org_name)
    if not org:
        raise ValueError("Organization not found")
    
    org_coll = get_org_collection(org["collection_name"])
    user_doc = {
        "_id": ObjectId(),
        **user_data.dict(),
        "created_at": datetime.utcnow()
    }
    
    result = await org_coll.insert_one(user_doc)
    user_doc["_id"] = str(result.inserted_id)
    return user_doc

async def get_users_in_org(org_name: str, skip: int = 0, limit: int = 10):
    """List users in organization"""
    org = await get_organization_by_name(org_name)
    if not org:
        raise ValueError("Organization not found")
    
    org_coll = get_org_collection(org["collection_name"])
    users = []
    async for user in org_coll.find({}).skip(skip).limit(limit):
        user["_id"] = str(user["_id"])
        users.append(user)
    return users
```

#### 3. Add API Endpoints

```python
# In routes.py
@router.post("/org/{org_name}/users")
async def create_user(
    org_name: str,
    user: UserCreate,
    admin=Depends(get_current_admin)
):
    """Create user in organization"""
    # Verify admin belongs to organization
    if admin["org_name"] != org_name:
        raise HTTPException(status_code=403, detail="Forbidden")
    
    try:
        user_obj = await create_user_in_org(org_name, user)
        return user_obj
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/org/{org_name}/users")
async def list_users(
    org_name: str,
    skip: int = 0,
    limit: int = 10
):
    """List users in organization"""
    try:
        users = await get_users_in_org(org_name, skip, limit)
        return users
    except ValueError:
        raise HTTPException(status_code=404, detail="Organization not found")
```

#### 4. Write Tests

```python
# In tests/test_org_service.py
@pytest.mark.asyncio
async def test_create_user_in_org():
    from app.models import UserCreate
    
    # Create organization first
    org = await create_organization("user-test-org", "admin@test.com", "pass")
    
    # Create user
    user_data = UserCreate(
        first_name="John",
        last_name="Doe",
        email="john@test.com",
        role="member"
    )
    
    user = await create_user_in_org("user-test-org", user_data)
    
    assert user["first_name"] == "John"
    assert user["email"] == "john@test.com"
    assert user["role"] == "member"
```

---

## Testing

### Test Structure

```
tests/
├── __init__.py
├── test_org_service.py         # Service tests
├── test_auth.py               # Auth tests
└── test_routes.py             # Integration tests
```

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov

# Run all tests
pytest

# Run specific test file
pytest tests/test_org_service.py

# Run with coverage
pytest --cov=app tests/

# Run with verbose output
pytest -v tests/

# Run specific test
pytest tests/test_org_service.py::test_create_organization -v
```

### Writing Tests

```python
import pytest
from app.services.org_service import create_organization

@pytest.mark.asyncio
async def test_create_organization():
    """Test organization creation"""
    org = await create_organization("test-org", "admin@test.com", "pass")
    
    # Assert results
    assert org["organization_name"] == "test-org"
    assert org["collection_name"] == "org_test-org"
    assert "password_hash" not in org["admin"]  # Should not expose hash
    
    # Clean up
    from app.services.org_service import delete_organization
    await delete_organization("test-org")

@pytest.fixture
async def test_org():
    """Fixture for test organization"""
    org = await create_organization("fixture-org", "admin@fixture.com", "pass")
    yield org
    # Cleanup
    from app.services.org_service import delete_organization
    await delete_organization("fixture-org")
```

---

## Debugging

### Enable Debug Logging

```python
# In app/main.py
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Use in routes
logger.debug(f"Creating org: {org_name}")
logger.error(f"Error: {e}")
```

### Common Debugging Scenarios

#### MongoDB Connection Issues

```python
# Test connection
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio

async def test_mongo():
    client = AsyncIOMotorClient("<REDACTED_MONGODB_URI>
    try:
        await client.admin.command("ping")
        print("Connected!")
    except Exception as e:
        print(f"Error: {e}")

asyncio.run(test_mongo())
```

#### JWT Token Issues

```python
# Inspect token
import jwt
from app.config import JWT_SECRET, JWT_ALGORITHM

token = "your.jwt.token"
try:
    payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    print(f"Valid token: {payload}")
except jwt.ExpiredSignatureError:
    print("Token expired")
except jwt.InvalidTokenError:
    print("Invalid token")
```

#### Password Hashing Issues

```python
# Test bcrypt
from app.auth import hash_password, verify_password

password = "TestPass123"
hashed = hash_password(password)
print(f"Original: {password}")
print(f"Hashed: {hashed}")
print(f"Verify: {verify_password(password, hashed)}")
```

---

## Performance Optimization

### Database Indexing

```javascript
// In MongoDB Shell
// Create indexes for faster queries
db.organizations.createIndex({ "organization_name": 1 }, { unique: true });
db.organizations.createIndex({ "admin.email": 1 });
db.organizations.createIndex({ "created_at": -1 });

// Check indexes
db.organizations.getIndexes();

// Remove unused index
db.organizations.dropIndex("index_name");
```

### Query Optimization

```python
# Use projection to reduce data transfer
async def get_org_light(org_name: str):
    """Get org metadata only, exclude admin credentials"""
    return await master_db.organizations.find_one(
        {"organization_name": org_name},
        {"admin.password_hash": 0}  # Exclude password hash
    )

# Use proper find options
async def list_orgs_paginated(skip: int = 0, limit: int = 10):
    """List organizations with pagination"""
    orgs = []
    async for org in master_db.organizations.find().skip(skip).limit(limit):
        orgs.append(org)
    return orgs
```

### Caching Strategy

```python
# Add simple caching
from datetime import datetime, timedelta

org_cache = {}
cache_ttl = 60  # 60 seconds

async def get_organization_cached(org_name: str):
    """Get org with caching"""
    now = datetime.utcnow()
    
    if org_name in org_cache:
        org, timestamp = org_cache[org_name]
        if (now - timestamp).seconds < cache_ttl:
            return org
    
    org = await get_organization_by_name(org_name)
    org_cache[org_name] = (org, now)
    return org

# Clear cache on update
async def update_organization_cached(...):
    result = await update_organization(...)
    org_cache.pop(current_name, None)  # Invalidate cache
    return result
```

### Async/Await Best Practices

```python
# ✅ Correct: Parallel operations
async def create_multiple_orgs(orgs_data):
    """Create multiple organizations in parallel"""
    tasks = [
        create_organization(name, email, password)
        for name, email, password in orgs_data
    ]
    results = await asyncio.gather(*tasks)
    return results

# ❌ Avoid: Sequential operations
async def create_multiple_orgs_slow(orgs_data):
    """Inefficient: creates one at a time"""
    results = []
    for name, email, password in orgs_data:
        result = await create_organization(name, email, password)
        results.append(result)
    return results
```

---

## Deployment

### Staging Deployment

```bash
# Build Docker image
docker build -t org-management-api:staging .

# Run with environment config
docker run -d \
  --name org-api-staging \
  -p 8001:8000 \
  -e MONGO_URI=<REDACTED_MONGODB_URI> \
  -e JWT_SECRET=staging-secret \
  org-management-api:staging
```

### Production Deployment

```bash
# Use docker-compose with production settings
docker-compose -f docker-compose.prod.yml up -d

# Or deploy to Kubernetes
kubectl apply -f deployment.yaml
```

### Environment Configuration for Production

```bash
# Generate strong JWT secret
python -c "import secrets; print(secrets.token_hex(32))"

# Set in environment or secrets manager
export JWT_SECRET="generated-secret-key"
export MONGO_URI="<REDACTED_MONGODB_URI>/master_db"
export ACCESS_TOKEN_EXPIRES_MINUTES="30"
```

---

## Troubleshooting

### Issue: "Cannot connect to MongoDB"

**Causes & Solutions:**
```bash
# 1. MongoDB not running
docker run -d -p 27017:27017 mongo:latest

# 2. Wrong connection string
# Check MONGO_URI environment variable
echo $MONGO_URI

# 3. Firewall blocking connection
# Allow port 27017 in firewall

# 4. MongoDB Atlas authentication
# Use full connection string: <REDACTED_MONGODB_URI>
```

### Issue: "Invalid token" on protected route

**Causes & Solutions:**
```python
# 1. Token expired
# Login again to get new token

# 2. Wrong secret
# Verify JWT_SECRET matches during token creation/verification

# 3. Missing Authorization header
# Use: Authorization: Bearer <token>

# 4. Token format
# Correct: Bearer eyJ...
# Wrong: Token eyJ... or just eyJ...
```

### Issue: "Organization already exists"

**Causes & Solutions:**
```python
# 1. Try to create duplicate
# Delete organization first: DELETE /org/delete
# Or rename: PUT /org/update with new_name

# 2. Database index issue
# Verify unique index exists
db.organizations.createIndex({ "organization_name": 1 }, { unique: true })
```

### Issue: Database connection pool exhausted

**Solutions:**
```python
# 1. Increase pool size in connection string
MONGO_URI = "<REDACTED_MONGODB_URI>

# 2. Implement connection pooling management
# Motor handles this automatically, but check metrics

# 3. Add monitoring
# Track active connections
db.serverStatus().connections
```

---

## Common Tasks

### Add New API Endpoint

```python
# 1. Define Pydantic models (models.py)
class NewRequest(BaseModel):
    field1: str
    field2: int

# 2. Add service method (services/org_service.py)
async def new_operation(org_name: str, data: dict):
    # Business logic
    pass

# 3. Add route (routes.py)
@router.post("/org/{org_name}/operation")
async def new_endpoint(org_name: str, req: NewRequest):
    result = await new_operation(org_name, req.dict())
    return result

# 4. Test the endpoint
curl -X POST http://localhost:8000/org/myorg/operation \
  -H "Content-Type: application/json" \
  -d '{"field1": "value", "field2": 42}'
```

### Update Database Schema

```python
# 1. Create migration script
# scripts/migration.js

# 2. Run migration
mongosh < scripts/migration.js

# 3. Update models (models.py) to match schema

# 4. Update service methods if needed

# 5. Run tests
pytest tests/
```

### Add Rate Limiting

```python
# 1. Install slowapi
pip install slowapi

# 2. Add to routes
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.post("/org/create")
@limiter.limit("10/minute")
async def org_create(payload: OrgCreate):
    # Rate limited to 10 requests per minute
    pass
```

### Implement Caching with Redis

```python
# 1. Install redis
pip install aioredis

# 2. Set up connection (db.py)
import aioredis
redis = aioredis.Redis()

# 3. Use in service
async def get_cached_org(org_name: str):
    cached = await redis.get(f"org:{org_name}")
    if cached:
        return json.loads(cached)
    
    org = await get_organization_by_name(org_name)
    await redis.setex(f"org:{org_name}", 3600, json.dumps(org))
    return org
```

---

## Performance Monitoring

### Key Metrics to Track

```python
import time
from functools import wraps

def track_performance(func):
    """Decorator to track function execution time"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start = time.time()
        result = await func(*args, **kwargs)
        duration = time.time() - start
        print(f"{func.__name__} took {duration:.3f}s")
        return result
    return wrapper

@track_performance
async def create_organization(...):
    # Business logic
    pass
```

### Logging Strategy

```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Use in code
logger.info(f"Organization created: {org_name}")
logger.error(f"Failed to create org: {error}")
logger.debug(f"Token payload: {payload}")
```

---

## Version Control

### Git Workflow

```bash
# Create feature branch
git checkout -b feature/user-management

# Make changes
git add .
git commit -m "Add user management endpoints"

# Push to remote
git push origin feature/user-management

# Create pull request and get review

# Merge after approval
git checkout main
git merge feature/user-management
git push origin main
```

### Commit Message Convention

```
<type>: <subject>
<body>
<footer>

Types: feat, fix, docs, style, refactor, test, chore
Example:
feat: add user management endpoints

- Add POST /org/{org_name}/users
- Add GET /org/{org_name}/users
- Add DELETE /org/{org_name}/users/{user_id}

Closes #123
```

---

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [Motor Documentation](https://motor.readthedocs.io/)
- [JWT Documentation](https://tools.ietf.org/html/rfc7519)
- [Bcrypt Documentation](https://github.com/pyca/bcrypt)
- [Pydantic Documentation](https://docs.pydantic.dev/)

---

## Support

For questions or issues:
1. Check README.md for basic setup
2. Review ARCHITECTURE.md for design
3. See DESIGN_DECISIONS.md for rationale
4. Check API_TESTING.py for examples
5. Review code comments and docstrings
