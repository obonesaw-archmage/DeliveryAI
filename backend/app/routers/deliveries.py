from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import schemas, models
import secrets
import string
from datetime import datetime, timedelta


router = APIRouter()


def generate_tracking_number() -> str:
    """Generate a unique tracking number."""
    prefix = "DA"  # DeliveryAI prefix
    timestamp = datetime.now().strftime("%Y%m%d")
    random_part = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
    return f"{prefix}{timestamp}{random_part}"


@router.post("", response_model=schemas.DeliveryResponse)
async def create_delivery(
    delivery: schemas.DeliveryCreate,
    db: Session = Depends(get_db)
):
    """
    Register a new delivery request.
    
    Creates delivery with selected route and generates tracking number.
    """
    # Verify route exists
    route = db.query(models.Route).filter(models.Route.id == delivery.route_id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    
    # Create package
    package = models.Package(
        weight_kg=delivery.package.weight_kg,
        length_cm=delivery.package.length_cm,
        width_cm=delivery.package.width_cm,
        height_cm=delivery.package.height_cm,
        category=delivery.package.category,
        fragile=delivery.package.fragile,
        description=delivery.package.description,
        insured_value=delivery.package.insured_value
    )
    db.add(package)
    db.flush()
    
    # Generate tracking number
    tracking_number = generate_tracking_number()
    
    # Calculate estimated delivery date
    estimated_delivery = datetime.now() + timedelta(hours=route.estimated_duration_hours)
    
    # Create delivery
    # Note: For prototype, user_id is set to 1 (default user)
    # In production, get user_id from authentication
    new_delivery = models.Delivery(
        tracking_number=tracking_number,
        user_id=1,  # TODO: Get from auth
        package_id=package.id,
        route_id=route.id,
        status=models.DeliveryStatus.PENDING,
        sender_name=delivery.sender_name,
        sender_phone=delivery.sender_phone,
        sender_address=delivery.sender_address,
        recipient_name=delivery.recipient_name,
        recipient_phone=delivery.recipient_phone,
        recipient_address=delivery.recipient_address,
        total_cost=route.estimated_cost,
        currency=route.currency,
        estimated_delivery_date=estimated_delivery,
        notes=delivery.notes
    )
    
    db.add(new_delivery)
    db.commit()
    db.refresh(new_delivery)
    
    # Initialize leg statuses
    for leg in route.legs:
        leg_status = models.DeliveryLegStatus(
            delivery_id=new_delivery.id,
            leg_id=leg.id,
            status=models.LegStatus.PENDING,
            updated_by="system"
        )
        db.add(leg_status)
    
    db.commit()
    db.refresh(new_delivery)
    
    return new_delivery


@router.get("/{delivery_id}", response_model=schemas.DeliveryResponse)
async def get_delivery(delivery_id: int, db: Session = Depends(get_db)):
    """Get delivery details by ID."""
    delivery = db.query(models.Delivery).filter(models.Delivery.id == delivery_id).first()
    
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    
    return delivery


@router.get("/{delivery_id}/track", response_model=schemas.TrackingResponse)
async def track_delivery(delivery_id: int, db: Session = Depends(get_db)):
    """
    Track delivery with leg-by-leg status updates.
    
    Returns current status, location, and progress percentage.
    """
    delivery = db.query(models.Delivery).filter(models.Delivery.id == delivery_id).first()
    
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    
    # Get all leg statuses
    leg_statuses = db.query(models.DeliveryLegStatus).filter(
        models.DeliveryLegStatus.delivery_id == delivery_id
    ).order_by(models.DeliveryLegStatus.timestamp).all()
    
    # Calculate progress
    total_legs = len(delivery.route.legs)
    completed_legs = sum(1 for ls in leg_statuses if ls.status == models.LegStatus.COMPLETED)
    progress = (completed_legs / total_legs * 100) if total_legs > 0 else 0
    
    # Find current leg
    current_leg = None
    for leg_status in leg_statuses:
        if leg_status.status == models.LegStatus.IN_PROGRESS:
            current_leg = leg_status.leg
            break
    
    return schemas.TrackingResponse(
        delivery=delivery,
        leg_statuses=leg_statuses,
        current_leg=current_leg,
        progress_percentage=progress
    )


@router.put("/{delivery_id}/status")
async def update_delivery_status(
    delivery_id: int,
    status_update: schemas.DeliveryLegStatusCreate,
    db: Session = Depends(get_db)
):
    """
    Update delivery status manually or via OCR.
    
    Used for manual status updates when carrier API is not available.
    """
    delivery = db.query(models.Delivery).filter(models.Delivery.id == delivery_id).first()
    
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    
    # Create new leg status entry
    leg_status = models.DeliveryLegStatus(
        delivery_id=delivery_id,
        leg_id=status_update.leg_id,
        status=status_update.status,
        current_location=status_update.current_location,
        current_lat=status_update.current_lat,
        current_lng=status_update.current_lng,
        notes=status_update.notes,
        image_url=status_update.image_url,
        updated_by=status_update.updated_by
    )
    
    db.add(leg_status)
    
    # Update overall delivery status based on leg statuses
    if status_update.status == models.LegStatus.COMPLETED:
        # Check if all legs are completed
        all_legs = db.query(models.RouteLeg).filter(
            models.RouteLeg.route_id == delivery.route_id
        ).count()
        
        completed_count = db.query(models.DeliveryLegStatus).filter(
            models.DeliveryLegStatus.delivery_id == delivery_id,
            models.DeliveryLegStatus.status == models.LegStatus.COMPLETED
        ).count()
        
        if completed_count >= all_legs:
            delivery.status = models.DeliveryStatus.DELIVERED
            delivery.actual_delivery_date = datetime.now()
        else:
            delivery.status = models.DeliveryStatus.IN_TRANSIT
    elif status_update.status == models.LegStatus.IN_PROGRESS:
        delivery.status = models.DeliveryStatus.IN_TRANSIT
    elif status_update.status == models.LegStatus.FAILED:
        delivery.status = models.DeliveryStatus.FAILED
    
    db.commit()
    
    return {"message": "Status updated successfully", "delivery_status": delivery.status}


@router.get("", response_model=List[schemas.DeliveryResponse])
async def list_deliveries(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all deliveries with pagination."""
    deliveries = db.query(models.Delivery).offset(skip).limit(limit).all()
    return deliveries
