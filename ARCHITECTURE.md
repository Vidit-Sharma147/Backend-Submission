"""
ARCHITECTURE.md - Detailed Architecture Documentation

This document provides a comprehensive overview of the Organization Management Service
architecture, design decisions, and scalability considerations.
"""

# Architecture Overview

## System Components

### 1. API Layer (FastAPI)
- **Framework**: FastAPI with async/await support
- **Validation**: Pydantic models for request/response serialization
- **Documentation**: Automatic OpenAPI (Swagger) documentation at /docs

#### Endpoints Structure:
```
/org/create (POST)      - Create new organization
/org/get (GET)          - Retrieve organization metadata
/org/update (PUT)       - Update organization details
/org/delete (DELETE)    - Delete organization (authenticated)
/admin/login (POST)     - Admin authentication
```

### 2. Service Layer
**File**: `app/services/org_service.py`

Implements business logic:
- Organization creation with validation
- Dynamic collection creation
- Organization metadata management
- Authentication service
- Organization deletion with cleanup

### 3. Authentication Layer
**File**: `app/auth.py`

Security features:
- **Password Hashing**: bcrypt with auto-salting
- **JWT Tokens**: HS256 algorithm
- **Token Payload**:
  - `admin_email`: Admin email address
  - `org_name`: Organization name
  - `org_id`: MongoDB ObjectId
  - `exp`: Token expiration timestamp

### 4. Database Layer
**Files**: `app/db.py`, `app/config.py`

MongoDB integration:
- **Driver**: Motor (async-compatible MongoDB driver)
- **Master Database**: Central registry of all organizations
- **Dynamic Collections**: Per-organization data storage
- **Connection Pooling**: Automatic by Motor

## Data Flow

### Organization Creation Flow
```
1. Client sends: POST /org/create
   ├─ organization_name
   ├─ email (admin)
   └─ password (admin)

2. Route Handler validates input (Pydantic)

3. Service Layer (org_service.py):
   ├─ Check if organization name already exists
   ├─ Hash admin password using bcrypt
   ├─ Create MongoDB collection (org_<name>)
   ├─ Insert organization record to master_db.organizations
   └─ Return success with metadata

4. Response to client:
   ├─ organization_name
   ├─ collection_name
   └─ created_at
```

### Admin Login Flow
```
1. Client sends: POST /admin/login
   ├─ email
   └─ password

2. Service finds organization by admin.email

3. Verify password:
   ├─ Retrieve password_hash from database
   ├─ Use bcrypt to verify plain password against hash
   └─ Return None if invalid

4. If valid:
   ├─ Create JWT token with:
   │  ├─ admin_email
   │  ├─ org_name
   │  ├─ org_id
   │  └─ exp (current_time + 60 minutes)
   └─ Return token to client

5. Client includes token:
   Authorization: Bearer <token>
```

### Protected Endpoint Flow (e.g., DELETE /org/delete)
```
1. Client sends request with Authorization header
   Authorization: Bearer eyJhbGc...

2. FastAPI security dependency (get_current_admin):
   ├─ Extract token from header
   ├─ Decode JWT using JWT_SECRET
   ├─ Validate signature and expiration
   └─ Return payload or raise 401 error

3. Route handler receives decoded token as admin dict:
   ├─ admin_email
   ├─ org_name
   ├─ org_id
   └─ exp

4. Authorization check:
   ├─ Verify requested org matches token.org_name
   └─ Reject if mismatch (403 Forbidden)

5. Execute deletion:
   ├─ Drop organization's collection
   └─ Delete organization record from master_db
```

## Database Schema

### Master Database Collections

#### organizations Collection
```javascript
Document Structure:
{
  _id: ObjectId("507f1f77bcf86cd799439011"),
  organization_name: "acme-corp",           // Unique
  collection_name: "org_acme-corp",
  connection: null,                          // Reserved for future use
  admin: {
    _id: ObjectId("507f1f77bcf86cd799439012"),
    email: "admin@acme.com",
    password_hash: "$2b$12$...",            // Bcrypt hash
    created_at: ISODate("2025-12-10T12:00:00Z")
  },
  created_at: ISODate("2025-12-10T12:00:00Z")
}

Indexes:
- { "organization_name": 1 } - UNIQUE (enforces uniqueness)
- { "admin.email": 1 } - For quick admin lookup during login
```

#### Organization Collections (e.g., org_acme-corp)
- Schema-less (flexible)
- Isolated data per organization
- Can store any JSON documents
- Independent of other org collections

## Scalability & Performance

### Single Database Approach (Current)

**Pros:**
- Simple architecture
- No cross-database transaction complexity
- Shared MongoDB infrastructure
- Easy backup and restore

**Cons:**
- MongoDB collection limit: ~64,000 per database
  - Suitable for up to ~60,000 organizations
- Resource contention between tenants
- Single point of failure (backup/failover needed)

**Performance Characteristics:**
- Collection creation: O(1) - negligible time
- Organization lookup: O(1) - indexed on organization_name
- Login: O(1) - indexed on admin.email
- Rename operation: O(n) - where n = documents in org collection

### Scaling Strategies

#### Level 1: Current Scale (0-1,000 orgs)
- Single Master DB
- All org collections in same database
- Per-org collection growth independent

#### Level 2: Medium Scale (1,000-10,000 orgs)
```
Master DB (metadata only)
├─ DB_Shard_0 (org_a, org_b, org_c, ...)
├─ DB_Shard_1 (org_d, org_e, org_f, ...)
├─ DB_Shard_2 (org_g, org_h, org_i, ...)
└─ ... (sharded by hash(org_name) % num_shards)
```

#### Level 3: Large Scale (10,000+ orgs)
```
Master Cluster
├─ Tenant Database Cluster #1 (small orgs)
├─ Tenant Database Cluster #2 (medium orgs)
├─ Tenant Database Cluster #3 (large orgs)
└─ Dedicated Clusters (high-value customers)
```

#### Level 4: Enterprise Scale
- Kubernetes deployment
- MongoDB Atlas sharding
- Tenant router (determines which cluster)
- Separate rate limiting per shard

## Security Considerations

### Authentication
✅ JWT with configurable expiry (default: 60 minutes)
✅ Bcrypt password hashing (cost factor: 12 by default)
✅ Bearer token in Authorization header
✅ Token payload validation

### Authorization
✅ Organization isolation via token.org_name
✅ Delete operations require valid token
✅ No cross-organization access possible

### Data Protection
⚠️ **Currently Missing** (add for production):
- TLS/SSL for MongoDB connection
- Encrypted at-rest in MongoDB
- Audit logging of all operations
- Password rotation policy
- Rate limiting on endpoints
- Input sanitization (Pydantic helps)
- CORS configuration

### Recommended Production Additions

```python
# Rate limiting
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)
@app.post("/org/create")
@limiter.limit("10/minute")
async def org_create(payload: OrgCreate):
    ...

# CORS
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization"],
)

# Request logging
import logging
logger = logging.getLogger(__name__)
logger.info(f"Admin login attempt: {email}")
```

## Error Handling

### Standardized Responses

**Success (200/201):**
```json
{
  "organization_name": "acme-corp",
  "collection_name": "org_acme-corp",
  "created_at": "2025-12-10T12:00:00Z"
}
```

**Client Error (400):**
```json
{
  "detail": "Organization already exists"
}
```

**Authentication Error (401):**
```json
{
  "detail": "Invalid credentials"
}
```

**Authorization Error (403):**
```json
{
  "detail": "Forbidden: can only delete your organization"
}
```

**Not Found (404):**
```json
{
  "detail": "Organization not found"
}
```

**Server Error (500):**
```json
{
  "detail": "Internal server error"
}
```

## Testing Strategy

### Unit Tests
- Test each service function independently
- Mock MongoDB responses
- Verify password hashing/verification
- Test JWT token creation/validation

### Integration Tests
- Actual MongoDB database
- Full request/response cycle
- Authentication flow
- Organization CRUD operations

### Load Testing
- Concurrent organization creation
- Bulk login attempts
- Query performance on large collections

### Example Test Case:
```python
@pytest.mark.asyncio
async def test_create_organization():
    org = await create_organization(
        "test-org", 
        "admin@test.com", 
        "SecurePass123"
    )
    
    assert org["organization_name"] == "test-org"
    assert org["collection_name"] == "org_test-org"
    
    # Verify collection exists in MongoDB
    org_coll = master_db["org_test-org"]
    assert org_coll is not None
```

## Deployment Patterns

### Development
```
Local machine
├─ FastAPI app (uvicorn with reload)
└─ MongoDB (local instance or Docker)
```

### Production - Small Scale
```
Single VM/Container
├─ FastAPI application (Gunicorn + Uvicorn workers)
└─ MongoDB connection (remote Atlas or self-managed)
```

### Production - Medium Scale
```
Kubernetes Cluster
├─ API Pods (replicated, load balanced)
├─ MongoDB (Atlas, sharded)
└─ Redis (caching, session store)
```

### Production - Large Scale
```
Multi-region Kubernetes
├─ Regional API clusters
├─ MongoDB sharded (geographically distributed)
├─ Cache layer (Redis Cluster)
└─ Observability (Prometheus, ELK, Jaeger)
```

## Monitoring & Observability

### Metrics to Track
- Request latency (p50, p95, p99)
- Organization creation rate
- Login success/failure rate
- Collection growth per organization
- MongoDB query performance

### Logging
- All API requests (method, path, status, latency)
- Authentication attempts (success/failure)
- Administrative actions (create, delete, update)
- Errors and exceptions

### Health Checks
```python
@app.get("/health")
async def health_check():
    # Verify MongoDB connection
    try:
        await master_db.command("ping")
        return {"status": "healthy"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}
```

## Future Enhancements

1. **Multi-Admin Support**
   - Multiple admins per organization
   - Role-based access control (RBAC)

2. **Organization Tiers**
   - Free, Pro, Enterprise plans
   - Storage limits per tier
   - Rate limiting per tier

3. **Audit Logging**
   - Track all API operations
   - Admin action history
   - Compliance reporting

4. **Webhooks**
   - Notify when organization is created/deleted
   - Integration with external systems

5. **API Keys**
   - Organization-specific API keys
   - Alternative to JWT for service-to-service

6. **Soft Deletes**
   - Mark orgs as deleted without removing data
   - Restore capability
   - Compliance with data retention policies

7. **Organization Settings**
   - Custom branding
   - Feature flags
   - Custom domain
   - SSO configuration
