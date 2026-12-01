
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.routes.imports import router as imports_router

app = FastAPI(
    title="AIBS API",
    description="AI Banking Intelligence System",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/api/v1/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "AIBS",
        "version": "0.1.0",
    }

app.include_router(imports_router, prefix="/api/v1")
