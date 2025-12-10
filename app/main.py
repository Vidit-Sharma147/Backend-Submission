from fastapi import FastAPI
from .routes import router

app = FastAPI(title="Organization Management Service")
app.include_router(router)

@app.get("/")
async def root():
    return {"message": "Organization Management Service is running"}
