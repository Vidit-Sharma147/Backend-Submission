from ..db import master_db, get_org_collection
from ..auth import hash_password, verify_password, create_access_token
from bson.objectid import ObjectId
from datetime import datetime
from typing import Optional

ORGS_COLL = "organizations"

async def create_organization(organization_name: str, email: str, password: str):
    # ensure unique organization name
    existing = await master_db[ORGS_COLL].find_one({"organization_name": organization_name})
    if existing:
        raise ValueError("Organization already exists")

    collection_name = f"org_{organization_name}"
    # create collection (Mongo creates collections lazily on insert; explicit create allowed)
    try:
        await master_db.create_collection(collection_name)
    except Exception:
        # ignore if already exists or server doesn't need explicit create
        pass

    admin_id = ObjectId()
    admin_doc = {
        "_id": admin_id,
        "email": email,
        "password_hash": hash_password(password),
        "created_at": datetime.utcnow(),
    }

    org_doc = {
        "organization_name": organization_name,
        "collection_name": collection_name,
        "connection": None,
        "admin": admin_doc,
        "created_at": datetime.utcnow(),
    }

    res = await master_db[ORGS_COLL].insert_one(org_doc)
    org_doc["_id"] = res.inserted_id
    return org_doc

async def get_organization_by_name(organization_name: str):
    org = await master_db[ORGS_COLL].find_one({"organization_name": organization_name})
    return org

async def update_organization(current_name: str, new_name: Optional[str], email: Optional[str], password: Optional[str]):
    org = await get_organization_by_name(current_name)
    if not org:
        raise ValueError("Organization not found")

    if new_name and new_name != current_name:
        # ensure not taken
        exists = await get_organization_by_name(new_name)
        if exists:
            raise ValueError("New organization name already exists")
        old_collection = org["collection_name"]
        new_collection = f"org_{new_name}"
        # create new collection and copy documents
        try:
            await master_db.create_collection(new_collection)
        except Exception:
            pass

        # copy (naive iterable copy)
        src = get_org_collection(old_collection)
        dst = get_org_collection(new_collection)
        async for doc in src.find({}):
            # remove _id so that Mongo will assign new ones or preserve if desired
            await dst.insert_one(doc)

        # drop old collection
        await master_db.drop_collection(old_collection)

        # update master doc
        org_update = {"organization_name": new_name, "collection_name": new_collection}
    else:
        org_update = {}

    if email:
        org_update.setdefault("admin", org.get("admin", {}))["email"] = email
    if password:
        org_update.setdefault("admin", org.get("admin", {}))["password_hash"] = hash_password(password)

    if org_update:
        await master_db[ORGS_COLL].update_one({"_id": org["_id"]}, {"$set": org_update})

    updated = await master_db[ORGS_COLL].find_one({"_id": org["_id"]})
    return updated

async def delete_organization(organization_name: str):
    org = await get_organization_by_name(organization_name)
    if not org:
        raise ValueError("Organization not found")
    collection_name = org.get("collection_name")
    # drop collection
    await master_db.drop_collection(collection_name)
    # remove master record
    await master_db[ORGS_COLL].delete_one({"_id": org["_id"]})
    return True

async def admin_login(email: str, password: str):
    # find org by admin email
    org = await master_db[ORGS_COLL].find_one({"admin.email": email})
    if not org:
        return None
    admin = org.get("admin")
    if not admin:
        return None
    if not verify_password(password, admin.get("password_hash")):
        return None

    token = create_access_token({"admin_email": email, "org_name": org["organization_name"], "org_id": str(org["_id"])})
    return {"access_token": token, "org": org}
