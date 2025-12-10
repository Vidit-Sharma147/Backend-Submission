"""
API Testing Guide
Example requests for testing the Organization Management Service
"""

# ============================================================================
# 1. CREATE ORGANIZATION
# ============================================================================
"""
Endpoint: POST /org/create
Description: Create a new organization with admin credentials

Request Example (Python requests):
"""

import requests

api_base = "http://localhost:8000"

# Create an organization
create_response = requests.post(
    f"{api_base}/org/create",
    json={
        "organization_name": "acme-corp",
        "email": "admin@acme.com",
        "password": "SecurePassword123!"
    }
)

print("Create Organization Response:")
print(create_response.json())
# Expected Response (201):
# {
#   "organization_name": "acme-corp",
#   "collection_name": "org_acme-corp",
#   "created_at": "2025-12-10T12:34:56.789Z"
# }


# ============================================================================
# 2. ADMIN LOGIN
# ============================================================================
"""
Endpoint: POST /admin/login
Description: Authenticate admin and get JWT token
"""

login_response = requests.post(
    f"{api_base}/admin/login",
    json={
        "email": "admin@acme.com",
        "password": "SecurePassword123!"
    }
)

print("\nAdmin Login Response:")
login_data = login_response.json()
print(login_data)
# Expected Response (200):
# {
#   "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
#   "token_type": "bearer"
# }

# Store the token for authenticated requests
access_token = login_data.get("access_token")
headers = {"Authorization": f"Bearer {access_token}"}


# ============================================================================
# 3. GET ORGANIZATION
# ============================================================================
"""
Endpoint: GET /org/get
Description: Retrieve organization metadata
"""

get_response = requests.get(
    f"{api_base}/org/get",
    params={"organization_name": "acme-corp"}
)

print("\nGet Organization Response:")
print(get_response.json())
# Expected Response (200):
# {
#   "_id": "507f1f77bcf86cd799439011",
#   "organization_name": "acme-corp",
#   "collection_name": "org_acme-corp",
#   "admin": {
#     "_id": "507f1f77bcf86cd799439012",
#     "email": "admin@acme.com",
#     "created_at": "2025-12-10T12:34:56.789Z"
#   },
#   "created_at": "2025-12-10T12:34:56.789Z"
# }


# ============================================================================
# 4. UPDATE ORGANIZATION
# ============================================================================
"""
Endpoint: PUT /org/update
Description: Update organization details (rename, change admin credentials)
"""

update_response = requests.put(
    f"{api_base}/org/update",
    json={
        "current_name": "acme-corp",
        "new_name": "acme-corporation",
        "email": "newadmin@acme.com",
        "password": "NewPassword456!"
    }
)

print("\nUpdate Organization Response:")
print(update_response.json())
# Expected Response (200):
# {
#   "_id": "507f1f77bcf86cd799439011",
#   "organization_name": "acme-corporation",
#   "collection_name": "org_acme-corporation",
#   "admin": {
#     "_id": "507f1f77bcf86cd799439012",
#     "email": "newadmin@acme.com",
#     "created_at": "2025-12-10T12:34:56.789Z"
#   },
#   "created_at": "2025-12-10T12:34:56.789Z"
# }


# ============================================================================
# 5. DELETE ORGANIZATION
# ============================================================================
"""
Endpoint: DELETE /org/delete
Description: Delete organization (requires authentication)

Note: Must use a token for the organization being deleted
"""

# Get new token with updated credentials
login_response2 = requests.post(
    f"{api_base}/admin/login",
    json={
        "email": "newadmin@acme.com",
        "password": "NewPassword456!"
    }
)
access_token2 = login_response2.json().get("access_token")
headers2 = {"Authorization": f"Bearer {access_token2}"}

delete_response = requests.delete(
    f"{api_base}/org/delete",
    params={"organization_name": "acme-corporation"},
    headers=headers2
)

print("\nDelete Organization Response:")
print(delete_response.json())
# Expected Response (200):
# {
#   "detail": "Organization deleted"
# }


# ============================================================================
# CURL EXAMPLES
# ============================================================================
"""
If you prefer using curl commands:

1. Create Organization:
curl -X POST http://localhost:8000/org/create \
  -H "Content-Type: application/json" \
  -d '{
    "organization_name": "techstart",
    "email": "admin@techstart.com",
    "password": "StartupPass123!"
  }'

2. Admin Login:
curl -X POST http://localhost:8000/admin/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@techstart.com",
    "password": "StartupPass123!"
  }'

3. Get Organization:
curl -X GET "http://localhost:8000/org/get?organization_name=techstart"

4. Update Organization:
curl -X PUT http://localhost:8000/org/update \
  -H "Content-Type: application/json" \
  -d '{
    "current_name": "techstart",
    "new_name": "techstart-io",
    "email": "newemail@techstart.io",
    "password": "UpdatedPass456!"
  }'

5. Delete Organization (with token):
curl -X DELETE "http://localhost:8000/org/delete?organization_name=techstart-io" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
"""


# ============================================================================
# POSTMAN COLLECTION FORMAT
# ============================================================================
"""
For Postman users, import this collection:

{
  "info": {
    "name": "Organization Management Service API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Create Organization",
      "request": {
        "method": "POST",
        "url": "{{base_url}}/org/create",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"organization_name\": \"my-org\",\n  \"email\": \"admin@my-org.com\",\n  \"password\": \"SecurePass123!\"\n}"
        }
      }
    },
    {
      "name": "Admin Login",
      "request": {
        "method": "POST",
        "url": "{{base_url}}/admin/login",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"email\": \"admin@my-org.com\",\n  \"password\": \"SecurePass123!\"\n}"
        }
      }
    },
    {
      "name": "Get Organization",
      "request": {
        "method": "GET",
        "url": {
          "raw": "{{base_url}}/org/get?organization_name=my-org",
          "host": ["{{base_url}}"],
          "path": ["org", "get"],
          "query": [{"key": "organization_name", "value": "my-org"}]
        }
      }
    },
    {
      "name": "Update Organization",
      "request": {
        "method": "PUT",
        "url": "{{base_url}}/org/update",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"current_name\": \"my-org\",\n  \"new_name\": \"my-org-updated\",\n  \"email\": \"newemail@my-org.com\",\n  \"password\": \"NewPassword456!\"\n}"
        }
      }
    },
    {
      "name": "Delete Organization",
      "request": {
        "method": "DELETE",
        "url": {
          "raw": "{{base_url}}/org/delete?organization_name=my-org-updated",
          "host": ["{{base_url}}"],
          "path": ["org", "delete"],
          "query": [{"key": "organization_name", "value": "my-org-updated"}]
        },
        "header": [{"key": "Authorization", "value": "Bearer {{access_token}}"}]
      }
    }
  ],
  "variable": [
    {"key": "base_url", "value": "http://localhost:8000"},
    {"key": "access_token", "value": ""}
  ]
}

Set the access_token variable after login for authenticated requests.
"""
