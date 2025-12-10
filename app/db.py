from motor.motor_asyncio import AsyncIOMotorClient
from .config import MONGO_URI, MASTER_DB

client = AsyncIOMotorClient(MONGO_URI)
master_db = client[MASTER_DB]

def get_org_collection(collection_name: str):
    """Return a handle to the organization-specific collection in the same DB.
    For a real multi-tenant system this could open separate DBs or different
    connections; here we use a per-collection pattern: `org_<name>`.
    """
    return master_db[collection_name]
