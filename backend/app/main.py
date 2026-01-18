from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import deliveries, routes, carriers, transit_points

# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Scalable pan-African delivery platform API",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(deliveries.router, prefix="/api/deliveries", tags=["deliveries"])
app.include_router(routes.router, prefix="/api/routes", tags=["routes"])
app.include_router(carriers.router, prefix="/api/carriers", tags=["carriers"])
app.include_router(transit_points.router, prefix="/api/transit-points", tags=["transit-points"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to DeliveryAI API",
        "version": settings.APP_VERSION,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION
    }
