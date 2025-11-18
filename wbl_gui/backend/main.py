"""
FastAPI application for WBL Studio GUI backend.
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from wbl_gui.backend.api import apply, health, plan, scan

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="WBL Studio API",
    description="Backend API for WBL Studio local web GUI",
    version="0.1.0",
)

# Configure CORS for local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite default
        "http://localhost:3000",  # Alternative dev server
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api")
app.include_router(scan.router, prefix="/api")
app.include_router(plan.router, prefix="/api")
app.include_router(apply.router, prefix="/api")


@app.on_event("startup")  # type: ignore
async def startup_event():
    """Log startup message."""
    logger.info("WBL Studio backend starting on http://localhost:8001")
    logger.info("API documentation available at http://localhost:8001/docs")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001, reload=True)

