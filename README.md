# Organization Management Service (FastAPI + MongoDB)

A multi-tenant organization management service built with FastAPI and MongoDB. This service provides secure organization creation, user authentication, and multi-tenant data isolation using dynamic MongoDB collections.

## Table of Contents
- [Features](#features)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [API Endpoints](#api-endpoints)
- [Architecture](#architecture)
- [Database Schema](#database-schema)
- [Design Choices & Trade-offs](#design-choices--trade-offs)
- [Deployment & Production Considerations](#deployment--production-considerations)

## Features

✅ **Multi-tenant Architecture**
- Create organizations with isolated data collections
- Dynamic collection creation (`org_<organization_name>`)
- Per-organization admin user management

✅ **Authentication & Security**
- JWT-based admin authentication
- Bcrypt password hashing
- Token-based access control

✅ **Organization Management**
- Create organizations with admin credentials
- Retrieve organization metadata
- Update organization details (name, admin email/password)
- Delete organizations (authenticated admin only)

✅ **RESTful API**
- Clean endpoint design following REST conventions
- Comprehensive error handling
- Input validation using Pydantic models

## Project Structure

```
rag/
├── app/
│   ├── __init__.py              # Package marker
│   ├── config.py                # Configuration (MongoDB URI, JWT secrets)
│   ├── db.py                    # Database initialization and utilities
│   ├── models.py                # Pydantic request/response models
│   ├── auth.py                  # Authentication logic (JWT, bcrypt)
│   ├── main.py                  # FastAPI application setup
│   ├── routes.py                # API endpoint definitions
│   └── services/
│       ├── __init__.py          # Package marker
│       └── org_service.py       # Organization business logic
├── tests/
│   ├── __init__.py              # Test package marker
│   └── test_org_service.py      # Unit tests (example template)
├── scripts/
│   ├── setup.bat                # Setup script (Windows)
│   ├── setup.sh                 # Setup script (Unix/Linux)
│   └── mongo-init.js            # MongoDB initialization script
├── requirements.txt             # Python dependencies
├── README.md                    # This file
├── ARCHITECTURE.md              # Detailed architecture documentation
├── DESIGN_DECISIONS.md          # Design choices and trade-offs
├── API_TESTING.py               # Example API test requests
├── .env.example                 # Example environment variables
├── docker-compose.yml           # Docker compose configuration
├── Dockerfile                   # Docker image definition
├── .gitignore                   # Git ignore patterns
└── LICENSE                      # License file
```

## Quick Start

### Prerequisites
- Python 3.8+
- MongoDB (running locally or accessible via URI)
- Git (optional, for version control)

### Installation & Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd rag
```

2. **Create and activate a virtual environment** (recommended)
```powershell
# PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

# Command Prompt
python -m venv venv
venv\Scripts\activate.bat
```

3. **Install dependencies**
```powershell
python -m pip install -r requirements.txt
```

4. **Start MongoDB**
```powershell
# Option 1: If MongoDB is installed and running as a service
# (Windows Service should already be running)

# Option 2: If using Docker
docker run -d -p 27017:27017 --name mongodb mongo:latest

# Option 3: Start MongoDB manually
mongod
```

5. **Set environment variables** (optional - defaults are provided)
```powershell
# PowerShell
$env:MONGO_URI = "<REDACTED_MONGODB_URI>
$env:MASTER_DB = "master_db"
$env:JWT_SECRET = "your-secret-key-here"

# Command Prompt
set MONGO_URI=<REDACTED_MONGODB_URI>
set MASTER_DB=master_db
set JWT_SECRET=your-secret-key-here
```

6. **Run the application**
```powershell
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

**API Documentation** (interactive Swagger UI):
```
http://localhost:8000/docs
```

## API Endpoints

### 1. Create Organization
**Endpoint:** `POST /org/create`

**Request Body:**
```json
{
  "organization_name": "acme-corp",
  "email": "admin@acme.com",
  "password": "SecurePassword123!"
}
```

**Response (200 OK):**
```json
{
  "organization_name": "acme-corp",
  "collection_name": "org_acme-corp",
  "created_at": "2025-12-10T12:34:56.789Z"
}
```

**Error (400):**
```json
{
  "detail": "Organization already exists"
}
```

---

### 2. Get Organization
**Endpoint:** `GET /org/get?organization_name=acme-corp`

**Response (200 OK):**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "organization_name": "acme-corp",
  "collection_name": "org_acme-corp",
  "connection": null,
  "admin": {
    "_id": "507f1f77bcf86cd799439012",
    "email": "admin@acme.com",
    "created_at": "2025-12-10T12:34:56.789Z"
  },
  "created_at": "2025-12-10T12:34:56.789Z"
}
```

**Error (404):**
```json
{
  "detail": "Organization not found"
}
```

---

### 3. Update Organization
**Endpoint:** `PUT /org/update`

**Request Body:**
```json
{
  "current_name": "acme-corp",
  "new_name": "acme-corporation",
  "email": "newemail@acme.com",
  "password": "NewPassword456!"
}
```

**Response (200 OK):**
```json
{
  "_id": "507f1f77bcf86cd799439011",
  "organization_name": "acme-corporation",
  "collection_name": "org_acme-corporation",
  "admin": {
    "_id": "507f1f77bcf86cd799439012",
    "email": "newemail@acme.com",
    "created_at": "2025-12-10T12:34:56.789Z"
  },
  "created_at": "2025-12-10T12:34:56.789Z"
}
```

**Note:** When renaming an organization:
- Old collection data is copied to new collection
- Old collection is deleted
- New collection name follows pattern: `org_<new_name>`

---

### 4. Delete Organization
**Endpoint:** `DELETE /org/delete?organization_name=acme-corp`

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response (200 OK):**
```json
{
  "detail": "Organization deleted"
}
```

**Error (403):**
```json
{
  "detail": "Forbidden: can only delete your organization"
}
```

**Error (401):**
```json
{
  "detail": "Invalid credentials"
}
```

---

### 5. Admin Login
**Endpoint:** `POST /admin/login`

**Request Body:**
```json
{
  "email": "admin@acme.com",
  "password": "SecurePassword123!"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Token Payload (decoded):**
```json
{
  "admin_email": "admin@acme.com",
  "org_name": "acme-corp",
  "org_id": "507f1f77bcf86cd799439011",
  "exp": 1702225000
}
```

**Error (401):**
```json
{
  "detail": "Invalid credentials"
}
```

---

## Architecture

### System Design Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Applications                        │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP/REST
┌────────────────────────▼────────────────────────────────────────┐
│                    FastAPI Application                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Route Layer (routes.py)                      │  │
│  │  /org/create  /org/get  /org/update  /org/delete        │  │
│  │  /admin/login                                            │  │
│  └────────────┬─────────────────────────────────────────────┘  │
│               │                                                  │
│  ┌────────────▼─────────────────────────────────────────────┐  │
│  │         Service Layer (services/org_service.py)          │  │
│  │  - Business logic for organization management            │  │
│  │  - Collection creation/deletion                          │  │
│  │  - Data migration during org rename                      │  │
│  └────────────┬─────────────────────────────────────────────┘  │
│               │                                                  │
│  ┌────────────┼─────────────────────────────────────────────┐  │
│  │  Authentication Layer (auth.py)                          │  │
│  │  - JWT token creation & validation                       │  │
│  │  - Bcrypt password hashing & verification               │  │
│  │  - Bearer token extraction                               │  │
│  └────────────┬─────────────────────────────────────────────┘  │
└────────────────┼───────────────────────────────────────────────┘
                 │
┌────────────────▼───────────────────────────────────────────────┐
│                    MongoDB (Single Cluster)                      │
│                                                                  │
│  ┌────────────────────────────────────────────────────────┐  │
│  │           Master Database (master_db)                  │  │
│  │                                                        │  │
│  │  ┌──────────────────────────────────────────────────┐ │  │
│  │  │  organizations Collection (Master Registry)      │ │  │
│  │  │  - org_id (ObjectId)                            │ │  │
│  │  │  - organization_name (unique)                   │ │  │
│  │  │  - collection_name (org_<name>)                 │ │  │
│  │  │  - admin { email, password_hash, _id }         │ │  │
│  │  │  - connection (reserved for future use)         │ │  │
│  │  │  - created_at (timestamp)                       │ │  │
│  │  └──────────────────────────────────────────────────┘ │  │
│  │                                                        │  │
│  │  ┌──────────────────────────────────────────────────┐ │  │
│  │  │  org_acme-corp (Organization Collection #1)     │ │  │
│  │  │  - Dynamic collection for tenant data           │ │  │
│  │  │  - Completely isolated from other orgs          │ │  │
│  │  └──────────────────────────────────────────────────┘ │  │
│  │                                                        │  │
│  │  ┌──────────────────────────────────────────────────┐ │  │
│  │  │  org_techstart (Organization Collection #2)     │ │  │
│  │  │  - Completely isolated from other orgs          │ │  │
│  │  └──────────────────────────────────────────────────┘ │  │
│  │                                                        │  │
│  │  ┌──────────────────────────────────────────────────┐ │  │
│  │  │  ... (more org collections as needed)           │ │  │
│  │  └──────────────────────────────────────────────────┘ │  │
│  │                                                        │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Key Components

**1. FastAPI Routes Layer** (`routes.py`)
- HTTP request handling
- Input validation using Pydantic models
- Error responses and status codes
- Bearer token authentication for protected endpoints

**2. Service Layer** (`services/org_service.py`)
- Core business logic for organization operations
- Database queries and collection management
- Data migration during organization rename
- Credential validation

**3. Authentication Module** (`auth.py`)
- JWT token generation and validation
- Bcrypt password hashing and verification
- Token payload structure: `{admin_email, org_name, org_id, exp}`
- Bearer token extraction from Authorization header

**4. Database Layer** (`db.py`, `config.py`)
- Motor (async MongoDB driver) initialization
- Master database connection management
- Collection accessor functions
- Configuration from environment variables

## Database Schema

### Master Database (`master_db`)

#### organizations Collection
```javascript
{
  _id: ObjectId,
  organization_name: String (unique index),
  collection_name: String,
  connection: Object | null,
  admin: {
    _id: ObjectId,
    email: String,
    password_hash: String (bcrypt),
    created_at: ISODate
  },
  created_at: ISODate
}
```

**Indexes:**
```javascript
db.organizations.createIndex({ "organization_name": 1 }, { unique: true })
db.organizations.createIndex({ "admin.email": 1 })
```

#### Organization Collections (e.g., `org_acme-corp`)
- Dynamically created when organization is created
- Can contain any schema (application-specific)
- Completely isolated from other organization collections
- Deleted when organization is deleted

## Design Choices & Trade-offs

### ✅ Advantages of This Architecture

1. **Single Cluster, Per-Collection Isolation**
   - Simple to set up and manage (no separate clusters per tenant)
   - Lower operational overhead
   - Cost-effective for moderate scale (100s-1000s of organizations)
   - Atomic transactions within organization

2. **Dynamic Collection Creation**
   - Collections created on-demand, not pre-allocated
   - Flexible schema per organization (if needed)
   - Easy to audit and manage organization data

3. **JWT + Bcrypt Security**
   - Stateless authentication (no session storage)
   - Password never stored in plain text
   - Token-based authorization prevents cross-org access
   - Short-lived tokens (configurable expiry)

4. **Modular Architecture**
   - Clear separation of concerns (routes → services → auth → db)
   - Easy to test and maintain
   - Simple to add new endpoints or business logic
   - Reusable authentication layer

### ⚠️ Trade-offs & Limitations

| Aspect | Trade-off | Mitigation |
|--------|-----------|-----------|
| **Collection Limits** | MongoDB has ~64k collection limit per DB; single-cluster becomes a bottleneck at 10k+ orgs | Scale to separate databases per region/shard or migrate to per-tenant DB approach |
| **Resource Contention** | All tenants share same cluster; one org's heavy workload impacts others | Implement rate-limiting, query timeouts, resource quotas per org |
| **Data Explosion** | No built-in data isolation at storage layer; requires careful access control | Implement row-level security at application layer, audit logging |
| **Backup Complexity** | Backing up one org means backing up entire cluster | Use MongoDB point-in-time recovery, incremental backups, or separate DBs for large orgs |
| **Scaling Writes** | Single cluster becomes bottleneck for write-heavy workloads | Sharding, or separate cluster/DB for high-volume organizations |

### 🚀 Better Architecture for Scale

For large-scale multi-tenant systems (1000+ organizations or high-throughput requirements), consider:

```
Option 1: Database-per-Tenant
├── Master DB (centralized)
├── org_acme-corp DB (separate database)
├── org_techstart DB (separate database)
└── ... (grows with tenants)

Option 2: Shard-per-Tenant
├── Master DB
├── Shard 0 (orgs 0-100)
├── Shard 1 (orgs 101-200)
└── ... (sharded by org hash)

Option 3: Cluster-per-Tier (Tiered Multi-Tenancy)
├── Master Cluster
├── Standard Cluster (small-medium orgs)
├── Premium Cluster (large orgs)
└── Enterprise Cluster (highest SLA)
```

### Why Single-Cluster Architecture is Chosen Here

1. ✅ Meets assignment requirements (one master DB with dynamic collections)
2. ✅ Simple, straightforward to implement and understand
3. ✅ Good for startups and moderate scale
4. ✅ Easy to migrate to better architecture later (data structure is same)
5. ✅ MongoDB's flexible schema supports per-org customization

## Deployment & Production Considerations

### Security Best Practices

```powershell
# 1. Use strong JWT secret (generate with secrets)
[System.Security.Cryptography.RNGCryptoServiceProvider]::new().GetBytes(32)

# 2. Store secrets in environment variables or secret manager
$env:JWT_SECRET = "<generated-secret>"
$env:MONGO_URI = "<REDACTED_MONGODB_URI>/master_db"

# 3. Use TLS for MongoDB connection
# mongodb+srv:// automatically uses TLS

# 4. Enable MongoDB authentication
# Add username/password to connection string
```

### Environment Configuration

**.env File** (for local development only, use secret manager for production):
```
MONGO_URI=<REDACTED_MONGODB_URI>
MASTER_DB=master_db
JWT_SECRET=your-generated-secret-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRES_MINUTES=60
```

### Running with Uvicorn (Production)

```powershell
# Single worker (development)
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Multiple workers (production)
# Using Gunicorn (Linux/macOS) or similar
# Windows: use IIS or multiple processes
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker Deployment

**Dockerfile:**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app/ ./app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**docker-compose.yml:**
```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      MONGO_URI: <REDACTED_MONGODB_URI>
      MASTER_DB: master_db
      JWT_SECRET: ${JWT_SECRET}
    depends_on:
      - mongo
  mongo:
    image: mongo:6.0
    volumes:
      - mongo_data:/data/db
volumes:
  mongo_data:
```

### Monitoring & Logging

Recommended additions for production:

```python
# app/logging.py - structured logging
import logging
from pythonjsonlogger import jsonlogger

logger = logging.getLogger(__name__)
handler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
handler.setFormatter(formatter)
logger.addHandler(handler)
```

### Testing

Create `tests/test_org_service.py`:
```python
import pytest
from app.services.org_service import create_organization, admin_login

@pytest.mark.asyncio
async def test_create_organization():
    org = await create_organization("test-org", "admin@test.com", "password")
    assert org["organization_name"] == "test-org"
    assert org["collection_name"] == "org_test-org"

@pytest.mark.asyncio
async def test_duplicate_org_creation():
    await create_organization("duplicate", "admin@test.com", "pass")
    with pytest.raises(ValueError):
        await create_organization("duplicate", "other@test.com", "pass")
```

### Performance Optimization Tips

1. **Add Database Indexes**
   ```javascript
   // In MongoDB Shell or setup script
   db.organizations.createIndex({ "organization_name": 1 }, { unique: true })
   db.organizations.createIndex({ "admin.email": 1 })
   ```

2. **Connection Pooling**
   - Motor/asyncio handle this automatically
   - Configure pool size: `MONGO_URI=<REDACTED_MONGODB_URI>

3. **Caching**
   - Use Redis for organization metadata caching
   - Invalidate on update/delete

4. **Rate Limiting**
   ```python
   from slowapi import Limiter
   limiter = Limiter(key_func=get_remote_address)
   @limiter.limit("10/minute")
   async def org_create(payload: OrgCreate):
       ...
   ```

## Development Setup

### Running Tests

```powershell
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/
```

### Code Quality

```powershell
# Linting
pip install pylint
pylint app/

# Type checking
pip install mypy
mypy app/

# Formatting
pip install black
black app/
```

## Documentation Files

### Additional Resources
- **[ARCHITECTURE.md](./ARCHITECTURE.md)** - Comprehensive system architecture overview
  - Component descriptions
  - Data flow diagrams
  - Scalability strategies
  - Security considerations
  - Monitoring and observability recommendations
  - Future enhancement ideas

- **[DESIGN_DECISIONS.md](./DESIGN_DECISIONS.md)** - Design choices and technical justifications
  - Framework selection (FastAPI vs Django vs Flask)
  - Database choice (MongoDB vs PostgreSQL vs DynamoDB)
  - Architecture patterns (single DB vs per-tenant)
  - Authentication approach (JWT vs sessions)
  - Trade-offs and when to reconsider decisions

- **[API_TESTING.py](./API_TESTING.py)** - Example API test requests
  - Python requests examples
  - CURL command examples
  - Postman collection format
  - Complete usage scenarios

- **.env.example** - Environment variables template
  - Copy to `.env` and configure for your environment
  - All available configuration options documented

---

## Docker Quick Start

### Using Docker Compose (Recommended)

```powershell
# Start all services (API + MongoDB)
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Clean up (remove volumes)
docker-compose down -v
```

**Access the API:**
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- MongoDB: localhost:27017

### Building and Running Manually

```powershell
# Build the Docker image
docker build -t org-management-api:latest .

# Run the container
docker run -d \
  --name org-api \
  -p 8000:8000 \
  -e MONGO_URI=<REDACTED_MONGODB_URI> \
  org-management-api:latest

# Check logs
docker logs -f org-api
```

---

## Environment Configuration Reference

### All Configuration Options

```
# MongoDB Configuration
MONGO_URI                  MongoDB connection string
                          Default: <REDACTED_MONGODB_URI>
                          Example: <REDACTED_MONGODB_URI>/

MASTER_DB                 Name of the master database
                         Default: master_db

# JWT Configuration
JWT_SECRET               Secret key for signing JWT tokens
                        Default: <REDACTED_JWT_SECRET>
                        ⚠️ CHANGE THIS IN PRODUCTION

JWT_ALGORITHM            JWT signing algorithm
                        Default: HS256
                        Options: HS256, HS384, HS512

ACCESS_TOKEN_EXPIRES_MINUTES   JWT token expiration time
                               Default: 60
                               Range: 5-1440 minutes

# API Configuration
API_HOST                 Host to bind the API server
                        Default: 0.0.0.0
                        Local: 127.0.0.1

API_PORT                 Port to run the API server
                        Default: 8000

# Logging
LOG_LEVEL               Logging level
                       Default: INFO
                       Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
```

---

## Production Deployment Checklist

- [ ] Generate strong JWT_SECRET (use `python -c "import secrets; print(secrets.token_hex(32))"`)
- [ ] Configure MongoDB with authentication enabled
- [ ] Use TLS for MongoDB connection (<REDACTED_MONGODB_URI>
- [ ] Set up CORS properly for your frontend domain
- [ ] Enable rate limiting on endpoints
- [ ] Configure logging and monitoring
- [ ] Set up automated backups for MongoDB
- [ ] Use environment secrets manager (not .env files)
- [ ] Enable audit logging for admin actions
- [ ] Configure firewall rules to restrict MongoDB access
- [ ] Set up health check endpoint monitoring
- [ ] Test disaster recovery procedures
- [ ] Review and update security headers
- [ ] Implement request validation and sanitization
- [ ] Set up alerting for errors and performance issues

---

## Troubleshooting

### MongoDB Connection Issues

```powershell
# Test connection locally
$env:MONGO_URI = "<REDACTED_MONGODB_URI>

# Verify MongoDB is running
netstat -an | findstr :27017

# Check MongoDB service status (Windows)
Get-Service MongoDB

# Start MongoDB service (Windows)
Start-Service MongoDB

# View MongoDB logs (Docker)
docker logs org-management-mongo
```

### JWT Token Issues

```python
# Decode a token to inspect it
import jwt
from app.config import JWT_SECRET, JWT_ALGORITHM

token = "your.jwt.token.here"
try:
    payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    print(payload)
except jwt.ExpiredSignatureError:
    print("Token has expired")
except jwt.InvalidTokenError:
    print("Invalid token")
```

### Password Verification Issues

```python
# Test bcrypt hashing and verification
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

password = "TestPassword123!"
hashed = pwd_context.hash(password)

# This should be True
print(pwd_context.verify(password, hashed))

# This should be False
print(pwd_context.verify("WrongPassword", hashed))
```

---

## License

This project is provided as-is for educational purposes. Modify and use as needed for your organization.

## Support & Questions

For issues or questions:
1. Check the **[API documentation](http://localhost:8000/docs)** when the application is running
2. Review **[ARCHITECTURE.md](./ARCHITECTURE.md)** for system design details
3. See **[DESIGN_DECISIONS.md](./DESIGN_DECISIONS.md)** for architectural justifications
4. Check **[API_TESTING.py](./API_TESTING.py)** for example requests

## Contributing

Contributions are welcome! Please:
1. Create a feature branch (`git checkout -b feature/amazing-feature`)
2. Make your changes
3. Run tests to ensure everything works
4. Submit a pull request with a clear description

## Changelog

### Version 1.0.0 (Initial Release)
- ✅ Organization CRUD operations
- ✅ Admin authentication with JWT
- ✅ Bcrypt password hashing
- ✅ Dynamic collection creation
- ✅ Multi-tenant isolation
- ✅ Comprehensive documentation
- ✅ Docker support
- ✅ Example tests
