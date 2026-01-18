from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime
from app.models import TransportType, DeliveryStatus, LegStatus


# ============= Base Schemas =============

class PackageBase(BaseModel):
    """Base package schema."""
    weight_kg: float = Field(..., gt=0, description="Package weight in kilograms")
    length_cm: Optional[float] = Field(None, gt=0)
    width_cm: Optional[float] = Field(None, gt=0)
    height_cm: Optional[float] = Field(None, gt=0)
    category: Optional[str] = None
    fragile: bool = False
    description: Optional[str] = None
    insured_value: Optional[float] = None


class PackageCreate(PackageBase):
    """Schema for creating a package."""
    pass


class PackageResponse(PackageBase):
    """Schema for package response."""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= Carrier Schemas =============

class CarrierBase(BaseModel):
    """Base carrier schema."""
    name: str
    type: TransportType
    api_enabled: bool = False
    countries_covered: Optional[List[str]] = None
    description: Optional[str] = None


class CarrierResponse(CarrierBase):
    """Schema for carrier response."""
    id: int
    is_active: bool
    pricing_model: Optional[dict] = None
    
    class Config:
        from_attributes = True


# ============= Transit Point Schemas =============

class TransitPointBase(BaseModel):
    """Base transit point schema."""
    name: str
    latitude: float
    longitude: float
    country: str
    city: str
    address: Optional[str] = None
    point_type: Optional[str] = "hub"


class TransitPointResponse(TransitPointBase):
    """Schema for transit point response."""
    id: int
    is_active: bool
    
    class Config:
        from_attributes = True


# ============= Route Leg Schemas =============

class RouteLegBase(BaseModel):
    """Base route leg schema."""
    leg_order: int
    transport_type: TransportType
    origin_address: str
    destination_address: str
    distance_km: Optional[float] = None
    estimated_duration_hours: Optional[float] = None
    estimated_cost: Optional[float] = None


class RouteLegResponse(RouteLegBase):
    """Schema for route leg response."""
    id: int
    carrier: Optional[CarrierResponse] = None
    booking_required: bool
    api_booking_available: bool
    
    class Config:
        from_attributes = True


# ============= Route Schemas =============

class RouteBase(BaseModel):
    """Base route schema."""
    origin_address: str
    destination_address: str
    total_distance_km: Optional[float] = None
    estimated_duration_hours: Optional[float] = None
    estimated_cost: Optional[float] = None
    currency: str = "XOF"


class RouteResponse(RouteBase):
    """Schema for route response."""
    id: int
    route_type: Optional[str] = None
    legs: List[RouteLegResponse] = []
    
    class Config:
        from_attributes = True


class RouteSuggestionRequest(BaseModel):
    """Schema for route suggestion request."""
    origin: str = Field(..., description="Origin address or coordinates")
    destination: str = Field(..., description="Destination address or coordinates")
    package: PackageCreate
    preference: Optional[str] = Field("balanced", description="Route preference: fast, cheap, balanced")


class RouteSuggestionResponse(BaseModel):
    """Schema for route suggestion response."""
    routes: List[RouteResponse]
    message: Optional[str] = None


# ============= Delivery Schemas =============

class DeliveryBase(BaseModel):
    """Base delivery schema."""
    sender_name: Optional[str] = None
    sender_phone: Optional[str] = None
    sender_address: Optional[str] = None
    recipient_name: str
    recipient_phone: str
    recipient_address: str
    notes: Optional[str] = None


class DeliveryCreate(DeliveryBase):
    """Schema for creating a delivery."""
    route_id: int
    package: PackageCreate


class DeliveryResponse(DeliveryBase):
    """Schema for delivery response."""
    id: int
    tracking_number: str
    status: DeliveryStatus
    total_cost: float
    currency: str
    estimated_delivery_date: Optional[datetime] = None
    actual_delivery_date: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    route: Optional[RouteResponse] = None
    package: Optional[PackageResponse] = None
    
    class Config:
        from_attributes = True


# ============= Tracking Schemas =============

class DeliveryLegStatusBase(BaseModel):
    """Base delivery leg status schema."""
    status: LegStatus
    current_location: Optional[str] = None
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    notes: Optional[str] = None


class DeliveryLegStatusCreate(DeliveryLegStatusBase):
    """Schema for creating delivery leg status."""
    delivery_id: int
    leg_id: int
    image_url: Optional[str] = None
    updated_by: str = "manual"


class DeliveryLegStatusResponse(DeliveryLegStatusBase):
    """Schema for delivery leg status response."""
    id: int
    timestamp: datetime
    leg: Optional[RouteLegResponse] = None
    
    class Config:
        from_attributes = True


class TrackingResponse(BaseModel):
    """Schema for tracking response."""
    delivery: DeliveryResponse
    leg_statuses: List[DeliveryLegStatusResponse]
    current_leg: Optional[RouteLegResponse] = None
    progress_percentage: float


# ============= User Schemas =============

class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    full_name: Optional[str] = None
    phone: Optional[str] = None


class UserCreate(UserBase):
    """Schema for creating a user."""
    password: str
    is_merchant: bool = False


class UserResponse(UserBase):
    """Schema for user response."""
    id: int
    is_active: bool
    is_merchant: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= Authentication Schemas =============

class Token(BaseModel):
    """Schema for JWT token."""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Schema for token data."""
    email: Optional[str] = None
