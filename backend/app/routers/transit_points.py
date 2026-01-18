from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import schemas, models


router = APIRouter()


@router.get("", response_model=List[schemas.TransitPointResponse])
async def list_transit_points(
    country: str = None,
    city: str = None,
    point_type: str = None,
    db: Session = Depends(get_db)
):
    """
    List all transit points (hubs, bus stations, drop-off locations).
    
    Optionally filter by country, city, or type.
    """
    query = db.query(models.TransitPoint).filter(models.TransitPoint.is_active == True)
    
    if country:
        query = query.filter(models.TransitPoint.country == country)
    
    if city:
        query = query.filter(models.TransitPoint.city.ilike(f"%{city}%"))
    
    if point_type:
        query = query.filter(models.TransitPoint.point_type == point_type)
    
    transit_points = query.all()
    return transit_points


@router.get("/{point_id}", response_model=schemas.TransitPointResponse)
async def get_transit_point(point_id: int, db: Session = Depends(get_db)):
    """Get details of a specific transit point."""
    point = db.query(models.TransitPoint).filter(models.TransitPoint.id == point_id).first()
    
    if not point:
        raise HTTPException(status_code=404, detail="Transit point not found")
    
    return point


@router.post("", response_model=schemas.TransitPointResponse)
async def create_transit_point(
    point: schemas.TransitPointBase,
    db: Session = Depends(get_db)
):
    """
    Create a new transit point (admin only).
    
    In production, this would require admin authentication.
    """
    new_point = models.TransitPoint(
        name=point.name,
        address=point.address,
        latitude=point.latitude,
        longitude=point.longitude,
        country=point.country,
        city=point.city,
        point_type=point.point_type
    )
    
    db.add(new_point)
    db.commit()
    db.refresh(new_point)
    
    return new_point
