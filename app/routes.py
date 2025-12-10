from fastapi import APIRouter, HTTPException, Depends
from .models import OrgCreate, OrgGet, OrgUpdate, AdminLogin, TokenResponse
from .services.org_service import create_organization, get_organization_by_name, update_organization, delete_organization, admin_login
from .auth import get_current_admin

router = APIRouter()


@router.post("/org/create")
async def org_create(payload: OrgCreate):
    try:
        org = await create_organization(payload.organization_name, payload.email, payload.password)
        # return basic metadata
        return {"organization_name": org["organization_name"], "collection_name": org["collection_name"], "created_at": org["created_at"]}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/org/get")
async def org_get(organization_name: str):
    org = await get_organization_by_name(organization_name)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    org["_id"] = str(org["_id"])
    # hide password hash
    if "admin" in org and "password_hash" in org["admin"]:
        org["admin"].pop("password_hash", None)
    return org


@router.put("/org/update")
async def org_update(payload: OrgUpdate):
    try:
        updated = await update_organization(payload.current_name, payload.new_name, payload.email, payload.password)
        updated["_id"] = str(updated["_id"])
        if "admin" in updated and "password_hash" in updated["admin"]:
            updated["admin"].pop("password_hash", None)
        return updated
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/org/delete")
async def org_delete(organization_name: str, admin=Depends(get_current_admin)):
    # only allow deletion if token belongs to same org
    token_org = admin.get("org_name")
    if token_org != organization_name:
        raise HTTPException(status_code=403, detail="Forbidden: can only delete your organization")
    try:
        await delete_organization(organization_name)
        return {"detail": "Organization deleted"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/admin/login", response_model=TokenResponse)
async def admin_login_route(payload: AdminLogin):
    res = await admin_login(payload.email, payload.password)
    if not res:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"access_token": res["access_token"]}
