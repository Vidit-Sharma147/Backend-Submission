import os

# MongoDB connection (default to localhost for local development)
MONGO_URI = os.getenv("MONGO_URI", "<REDACTED_MONGODB_URI>
MASTER_DB = os.getenv("MASTER_DB", "master_db")

# Require JWT secret to be provided via environment in non-development use.
# Do NOT rely on a hard-coded default secret in production.
JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
	raise RuntimeError("JWT_SECRET environment variable is required")

JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRES_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRES_MINUTES", "60"))
