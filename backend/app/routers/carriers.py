from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import schemas, models
from app.services.carrier_integration import CarrierIntegrationService


router = APIRouter()


@router.get("", response_model=List[schemas.CarrierResponse])
async def list_carriers(
    country: str = None,
    transport_type: str = None,
    db: Session = Depends(get_db)
):
    """
    List all available carriers.
    
    Optionally filter by country or transport type.
    """
    query = db.query(models.Carrier).filter(models.Carrier.is_active == True)
    
    if transport_type:
        query = query.filter(models.Carrier.type == transport_type)
    
    carriers = query.all()
    
    # Filter by country if specified
    if country:
        carriers = [c for c in carriers if c.countries_covered and country in c.countries_covered]
    
    return carriers


@router.get("/{carrier_id}", response_model=schemas.CarrierResponse)
async def get_carrier(carrier_id: int, db: Session = Depends(get_db)):
    """Get details of a specific carrier."""
    carrier = db.query(models.Carrier).filter(models.Carrier.id == carrier_id).first()
    
    if not carrier:
        raise HTTPException(status_code=404, detail="Carrier not found")
    
    return carrier


@router.post("/{carrier_id}/book")
async def book_with_carrier(
    carrier_id: int,
    delivery_data: dict,
    db: Session = Depends(get_db)
):
    """
    Book delivery with external carrier API or generate waybill for manual booking.
    
    Returns booking confirmation or waybill document.
    """
    carrier = db.query(models.Carrier).filter(models.Carrier.id == carrier_id).first()
    
    if not carrier:
        raise HTTPException(status_code=404, detail="Carrier not found")
    
    # Initialize carrier integration service
    # In production, get API key from secure storage
    integration = CarrierIntegrationService(carrier, api_key=None)
    
    # Book delivery
    result = await integration.book(delivery_data)
    
    return result
