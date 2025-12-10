# DESIGN_DECISIONS.md - Explanation of Design Choices

## Overview
This document explains the architectural decisions made in the Organization Management Service and discusses the trade-offs between different approaches.

---

## 1. Choice of Framework: FastAPI vs Django vs Flask

### Selected: FastAPI ✅

**Why FastAPI?**
- **Async/Await Support**: Native async support using Python 3.7+ asyncio
- **Performance**: Automatically generates OpenAPI documentation
- **Type Safety**: Built-in Pydantic integration for request/response validation
- **Modern**: Built with modern Python standards (async, type hints)
- **Easy to Learn**: Clean, intuitive API design
- **Production Ready**: Used by major companies (Netflix, Uber, etc.)

### Comparison Table

| Aspect | FastAPI | Django | Flask |
|--------|---------|--------|-------|
| **Async Support** | Native ✅ | Limited | Limited |
| **Performance** | Excellent ✅ | Good | Good |
| **Learning Curve** | Easy ✅ | Steep | Easy |
| **Built-in Features** | JWT, validation ✅ | ORM, auth | Minimal |
| **Documentation** | Auto-generated ✅ | Manual | Manual |
| **Startup Time** | Fast ✅ | Slow | Fast |
| **Scalability** | Great ✅ | Great | Good |
| **Microservices** | Ideal ✅ | Overkill | Good |

**Alternative Consideration**: Django would be overkill for this use case (brings ORM, admin panel, etc. we don't need), while Flask would lack built-in async support and validation.

---

## 2. Database Choice: MongoDB vs PostgreSQL vs DynamoDB

### Selected: MongoDB ✅

**Why MongoDB?**
- **Schema Flexibility**: Dynamic collections for each organization without schema migration
- **JSON Documents**: Natural fit for API request/response structures
- **Horizontal Scaling**: Built-in sharding for multi-tenant growth
- **No Joins Needed**: Each org is isolated, minimal cross-tenant queries
- **Per-Tenant Collections**: Aligns perfectly with multi-tenant architecture

### Comparison Table

| Aspect | MongoDB | PostgreSQL | DynamoDB |
|--------|---------|-----------|----------|
| **Schema Flexibility** | High ✅ | Low | Medium |
| **Multi-Tenant Ease** | Excellent ✅ | Good | Good |
| **Scalability** | Horizontal ✅ | Vertical | Automatic |
| **Cost** | Self-managed or Atlas ✅ | Self-managed | Pay-per-request |
| **Learning Curve** | Easy ✅ | Medium | Medium |
| **Backup/Restore** | Simple ✅ | Complex | AWS native |
| **Query Language** | Intuitive ✅ | SQL | Limited |
| **ACID Transactions** | Per-doc | Full ✅ | Limited |

**Why Not PostgreSQL?**
- Would require schema migrations for each org's table
- Foreign key constraints are complex with isolated schemas
- Vertical scaling limits for 1000s of organizations

**Why Not DynamoDB?**
- Limited query capabilities
- Expensive for moderate load
- Provider lock-in (AWS only)
- More complex for this use case

---

## 3. Architecture: Single Database vs Database-per-Tenant

### Selected: Single Database with Per-Collection Isolation ✅

**Chosen Design:**
```
Single Master DB (master_db)
├─ organizations collection (registry)
├─ org_acme-corp collection (tenant 1 data)
├─ org_techstart collection (tenant 2 data)
└─ ... (scales to ~60,000 collections)
```

### Comparison Table

| Aspect | Single DB (Chosen) | DB-per-Tenant | Cluster-per-Tenant |
|--------|-------------------|----------------|--------------------|
| **Operational Complexity** | Simple ✅ | Medium | Complex |
| **Cost** | Low ✅ | Medium | High |
| **Scalability** | 0-10k orgs ✅ | Unlimited | Unlimited |
| **Isolation** | Collection-level | Database-level | Cluster-level |
| **Backup** | Single backup | Multiple | Multiple |
| **Failover** | Shared | Per-tenant | Per-tier |
| **Development Speed** | Fast ✅ | Slower | Slowest |

**Why Single Database Initially?**
1. **Startup Phase**: Perfect for first 1,000 organizations
2. **Cost**: No additional infrastructure needed
3. **Simplicity**: Single connection, easier management
4. **Speed to Market**: Quick implementation
5. **Flexible Future**: Can migrate to DB-per-tenant later

**When to Scale?**
```
Growth Timeline:
- 0-1,000 orgs: Current architecture ✅
- 1,000-10,000 orgs: Add sharding/multiple DBs
- 10,000+ orgs: Database-per-tenant or cluster-per-tier
```

---

## 4. Authentication: JWT vs Sessions vs OAuth2

### Selected: JWT (JSON Web Tokens) ✅

**Why JWT?**
- **Stateless**: No session storage needed
- **Scalable**: Works across multiple servers/instances
- **Microservices-Friendly**: Easy for service-to-service communication
- **Mobile-Friendly**: Perfect for mobile apps and SPAs
- **Self-Contained**: Token contains all needed info

### Token Payload Design:
```json
{
  "admin_email": "admin@acme.com",
  "org_name": "acme-corp",
  "org_id": "507f1f77bcf86cd799439011",
  "exp": 1702225000
}
```

**Benefits:**
- Verify organization without DB lookup
- Prevent cross-org access (org_name in token)
- Traceability (admin_email and org_id)

### Comparison Table

| Aspect | JWT (Chosen) | Sessions | OAuth2 |
|--------|--------------|----------|--------|
| **Stateless** | Yes ✅ | No | Yes |
| **Scalability** | Horizontal ✅ | Limited | Horizontal |
| **Complexity** | Low ✅ | Low | High |
| **Refresh Token** | Manual | Automatic | Automatic |
| **Mobile** | Excellent ✅ | Poor | Excellent |
| **Security** | Good ✅ | Better | Better |
| **Setup Time** | Fast ✅ | Fast | Slow |

**Why Not Sessions?**
- Requires central session store (Redis)
- Doesn't scale well across regions
- Additional operational complexity

**Why Not OAuth2?**
- Overkill for simple admin authentication
- Adds complexity without benefit
- Would use OAuth2 if integrating third-party providers

---

## 5. Password Hashing: bcrypt vs Argon2 vs PBKDF2

### Selected: bcrypt ✅

**Why bcrypt?**
- **Adaptive Hashing**: Cost factor increases over time (future-proof)
- **No Salt Management**: Automatic salt generation and storage
- **Battle-Tested**: Industry standard since 2006
- **Simple**: Works without external dependencies (passlib integrates)

### Comparison Table

| Aspect | bcrypt (Chosen) | Argon2 | PBKDF2 |
|--------|-----------------|--------|--------|
| **Security** | Excellent ✅ | Excellent | Good |
| **Adaptive Cost** | Yes ✅ | Yes | No |
| **Popularity** | Very High ✅ | Growing | Legacy |
| **Simplicity** | Easy ✅ | Medium | Easy |
| **Performance** | Slow (by design) ✅ | Slow | Moderate |
| **Salt Handling** | Automatic ✅ | Manual | Manual |

**Why Not Argon2?**
- Newer, less battle-tested
- Slightly more complex
- bcrypt is sufficient for current needs

**Why Not PBKDF2?**
- Outdated algorithm
- Doesn't have adaptive cost factor
- More vulnerable to GPU attacks

**Implementation:**
```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hash password
password_hash = pwd_context.hash("SecurePassword123!")

# Verify password
is_valid = pwd_context.verify("SecurePassword123!", password_hash)
```

---

## 6. Authorization: Token-Based vs Role-Based Access Control (RBAC)

### Selected: Simple Token-Based (with RBAC as Future Enhancement) ✅

**Current Implementation:**
```python
# Simple: Token contains org_name
# Request to delete org must match token's org_name
async def org_delete(organization_name: str, admin=Depends(get_current_admin)):
    if admin["org_name"] != organization_name:
        raise HTTPException(status_code=403, detail="Forbidden")
```

**Future RBAC Extension:**
```python
# Token could contain:
{
  "admin_email": "...",
  "org_name": "...",
  "roles": ["admin", "manager"],  # Future
  "permissions": ["create_user", "delete_org"]  # Future
}
```

---

## 7. Error Handling Strategy

### Selected: Standard HTTP Status Codes + Detailed Error Messages ✅

**Implemented Responses:**

| Status | Usage | Example |
|--------|-------|---------|
| 200 | Success (GET, PUT, DELETE) | Organization retrieved |
| 201 | Created (POST) | Organization created |
| 400 | Bad Request | Invalid input, org name taken |
| 401 | Unauthorized | Invalid credentials, expired token |
| 403 | Forbidden | Wrong org deletion attempt |
| 404 | Not Found | Organization doesn't exist |
| 500 | Server Error | Database connection failure |

**Error Response Format:**
```json
{
  "detail": "Human-readable error message"
}
```

---

## 8. Collection Naming Convention

### Selected: `org_<organization_name>` ✅

**Why This Pattern?**
- Clear prefix indicates organization collection
- Easy to identify in admin tools
- Prevents name collisions with system collections
- Predictable name generation

**Alternative Considered:**
- UUID: `c8e7b0d2-...` (not human-readable)
- Numeric: `org_001` (not descriptive)

---

## 9. Async/Await vs Synchronous

### Selected: Fully Async ✅

**Implementation:**
```python
# All database operations use async drivers
async def create_organization(name: str, email: str, password: str):
    # Motor provides async MongoDB operations
    await master_db[ORGS_COLL].insert_one(org_doc)
```

**Benefits:**
- Handles 10,000+ concurrent requests efficiently
- Non-blocking I/O for database operations
- Better resource utilization
- Scales with fewer server resources

---

## 10. Validation: Where to Validate?

### Selected: Multi-Layer Validation ✅

**Three Layers:**

1. **Pydantic (Input)**: Type checking, format validation
```python
class OrgCreate(BaseModel):
    organization_name: str = Field(..., min_length=2)
    email: str  # automatically validates email format
    password: str
```

2. **Service Layer (Business Logic)**: Uniqueness, dependency validation
```python
existing = await master_db[ORGS_COLL].find_one({"organization_name": name})
if existing:
    raise ValueError("Organization already exists")
```

3. **Database (Constraints)**: Indexes, unique constraints
```javascript
db.organizations.createIndex({ "organization_name": 1 }, { unique: true })
```

---

## 11. Testing Strategy

### Selected: Pytest with Async Support ✅

**Why?**
- Works perfectly with async code
- Clear test syntax
- Great for unit and integration testing
- Provides fixtures and mocking capabilities

**Test Layers:**
- **Unit Tests**: Individual service functions
- **Integration Tests**: Full request/response cycle
- **E2E Tests**: Complete workflows

---

## 12. Deployment: Uvicorn vs Gunicorn vs Alternatives

### Selected: Uvicorn with Gunicorn for Production ✅

**Local Development:**
```bash
uvicorn app.main:app --reload --port 8000
```

**Production:**
```bash
# Using Gunicorn as process manager + Uvicorn workers
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

**Docker Recommendation:**
```dockerfile
# Use official Python image
FROM python:3.11-slim
# Install dependencies and run with Uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
```

---

## Summary of Key Design Decisions

| Decision | Choice | Reason |
|----------|--------|--------|
| **Framework** | FastAPI | Async, modern, performant |
| **Database** | MongoDB | Flexible schema, multi-tenant ready |
| **Architecture** | Single DB + Collections | Simple, cost-effective, scalable |
| **Authentication** | JWT | Stateless, scalable, modern |
| **Password Hashing** | bcrypt | Industry standard, adaptive cost |
| **Authorization** | Token-based | Simple, effective for current scope |
| **API Style** | REST | Standard, familiar, interoperable |
| **Async/Await** | Full async | Performance, scalability |
| **Validation** | Multi-layer | Robustness, security |
| **Testing** | Pytest | Async-friendly, clear syntax |
| **Deployment** | Docker + Uvicorn | Portable, scalable, standard |

---

## When to Reconsider These Decisions

### Scale Indicators for Architecture Changes:

**When Single Database Becomes a Bottleneck:**
- \> 10,000 organizations
- MongoDB hits collection limits (64k per DB)
- Write throughput exceeds MongoDB single-server capacity
- ➜ **Migrate to:** Sharding or Database-per-Tenant

**When JWT Becomes Problematic:**
- Tokens need real-time revocation (rare)
- Token size becomes an issue with many claims
- ➜ **Add:** Redis token blacklist for real-time revocation

**When Authentication Becomes Complex:**
- Multiple auth methods needed (OAuth, SAML)
- Complex role-based access control
- ➜ **Consider:** Auth0, Okta, or keycloak integration

**When Performance Becomes Critical:**
- Redis caching needed for frequent lookups
- Database replication across regions
- ➜ **Add:** Caching layer, read replicas, CDN

---

## Conclusion

This architecture balances **simplicity, performance, and scalability** for a startup/mid-scale multi-tenant system. Each decision can be revisited as requirements evolve, but the foundation is solid for the next 10,000 organizations.
