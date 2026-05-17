from fastapi import FastAPI
from app.api import health, ingest, status, chat
from app.core.logging import logger
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(
    title="Codebase RAG API",
    description="API for the Production-Grade RAG System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(ingest.router, tags=["Ingestion"])
app.include_router(status.router, tags=["Status"])
app.include_router(chat.router, tags=["Chat"])

@app.on_event("startup")
async def startup_event():
    logger.info("Starting up Codebase RAG API...")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down Codebase RAG API...")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
