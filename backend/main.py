"""
FastAPI application entry point — ISG Voice Agent Backend
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from db.database import init_db
from api.risk import router as risk_router
from api.worker import router as worker_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: tabloları oluştur
    await init_db()
    print("✅ Veritabanı hazır.")
    yield
    # Shutdown: temizlik
    print("🛑 Sunucu kapatılıyor.")


app = FastAPI(
    title="ISG Voice Agent API",
    description="İSG Risk Matrisi ses tabanlı giriş ve işçi güvenlik sorgu sistemi",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — tüm origin'lere izin ver (geliştirme için)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rotaları kaydet
app.include_router(risk_router)
app.include_router(worker_router)


@app.get("/health")
async def health():
    return JSONResponse({"status": "ok", "message": "ISG Voice Agent API çalışıyor"})


@app.get("/")
async def root():
    return JSONResponse({
        "message": "ISG Voice Agent API",
        "docs": "/docs",
        "health": "/health",
    })
