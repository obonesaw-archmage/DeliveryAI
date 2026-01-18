from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import schemas, models
from app.services.route_optimizer import RouteOptimizer


router = APIRouter()


@router.post("/suggest", response_model=schemas.RouteSuggestionResponse)
async def suggest_routes(
    request: schemas.RouteSuggestionRequest,
    db: Session = Depends(get_db)
):
    """
    Suggest optimal multi-leg routes based on origin, destination, and preferences.
    
    Returns top 3 route options with detailed leg breakdown.
    """
    # Create package
    package = models.Package(
        weight_kg=request.package.weight_kg,
        length_cm=request.package.length_cm,
        width_cm=request.package.width_cm,
        height_cm=request.package.height_cm,
        category=request.package.category,
        fragile=request.package.fragile,
        description=request.package.description
    )
    db.add(package)
    db.flush()
    
    # Get route suggestions
    optimizer = RouteOptimizer(db)
    routes = optimizer.suggest_routes(
        origin=request.origin,
        destination=request.destination,
        package=package,
        preference=request.preference
    )
    
    db.commit()
    
    # Refresh to load relationships
    for route in routes:
        db.refresh(route)
    
    return schemas.RouteSuggestionResponse(
        routes=routes,
        message=f"Found {len(routes)} route options"
    )


@router.get("/{route_id}", response_model=schemas.RouteResponse)
async def get_route(route_id: int, db: Session = Depends(get_db)):
    """Get details of a specific route."""
    route = db.query(models.Route).filter(models.Route.id == route_id).first()
    
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    
    return route
