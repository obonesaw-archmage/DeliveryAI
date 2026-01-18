from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class TransportType(str, enum.Enum):
    """Types of transport for delivery."""
    MOTORBIKE = "motorbike"
    BUS = "bus"
    COURIER = "courier"
    TRUCK = "truck"
    BICYCLE = "bicycle"


class DeliveryStatus(str, enum.Enum):
    """Delivery status stages."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    IN_TRANSIT = "in_transit"
    AT_TRANSIT_POINT = "at_transit_point"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    FAILED = "failed"
    CANCELLED = "cancelled"


class LegStatus(str, enum.Enum):
    """Individual leg status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class User(Base):
    """Merchant or customer accounts."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    phone = Column(String(50))
    is_active = Column(Boolean, default=True)
    is_merchant = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    deliveries = relationship("Delivery", back_populates="user")


class Carrier(Base):
    """Delivery service providers (Uber, Gozem, bus companies, etc.)."""
    __tablename__ = "carriers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    type = Column(Enum(TransportType), nullable=False)
    api_enabled = Column(Boolean, default=False)
    api_endpoint = Column(String(500))
    api_key_required = Column(Boolean, default=False)
    countries_covered = Column(JSON)  # ["NG", "GH", "SN"]
    pricing_model = Column(JSON)  # {"base": 500, "per_km": 50, "currency": "NGN"}
    description = Column(Text)
    contact_info = Column(JSON)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    route_legs = relationship("RouteLeg", back_populates="carrier")
    transit_points = relationship("TransitPoint", secondary="carrier_transit_points", back_populates="carriers")


class TransitPoint(Base):
    """Hubs, bus stations, drop-off locations."""
    __tablename__ = "transit_points"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    address = Column(Text)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    country = Column(String(3))  # ISO country code
    city = Column(String(255))
    point_type = Column(String(50))  # hub, bus_station, drop_off, pickup_point
    operating_hours = Column(JSON)
    contact_info = Column(JSON)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    carriers = relationship("Carrier", secondary="carrier_transit_points", back_populates="transit_points")
    origin_legs = relationship("RouteLeg", foreign_keys="RouteLeg.origin_point_id", back_populates="origin_point")
    destination_legs = relationship("RouteLeg", foreign_keys="RouteLeg.destination_point_id", back_populates="destination_point")


class CarrierTransitPoint(Base):
    """Association table for carriers and transit points."""
    __tablename__ = "carrier_transit_points"
    
    carrier_id = Column(Integer, ForeignKey("carriers.id"), primary_key=True)
    transit_point_id = Column(Integer, ForeignKey("transit_points.id"), primary_key=True)


class Package(Base):
    """Parcel details."""
    __tablename__ = "packages"
    
    id = Column(Integer, primary_key=True, index=True)
    length_cm = Column(Float)
    width_cm = Column(Float)
    height_cm = Column(Float)
    weight_kg = Column(Float, nullable=False)
    category = Column(String(100))  # electronics, documents, food, etc.
    fragile = Column(Boolean, default=False)
    special_requirements = Column(JSON)
    description = Column(Text)
    insured_value = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    deliveries = relationship("Delivery", back_populates="package")


class Route(Base):
    """Pre-defined or dynamically generated delivery paths."""
    __tablename__ = "routes"
    
    id = Column(Integer, primary_key=True, index=True)
    origin_address = Column(Text, nullable=False)
    origin_lat = Column(Float)
    origin_lng = Column(Float)
    destination_address = Column(Text, nullable=False)
    destination_lat = Column(Float)
    destination_lng = Column(Float)
    total_distance_km = Column(Float)
    estimated_duration_hours = Column(Float)
    estimated_cost = Column(Float)
    currency = Column(String(3), default="XOF")  # West African CFA franc
    route_type = Column(String(50))  # express, standard, economy
    is_cached = Column(Boolean, default=False)  # For frequently used routes
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    legs = relationship("RouteLeg", back_populates="route", order_by="RouteLeg.leg_order")
    deliveries = relationship("Delivery", back_populates="route")


class RouteLeg(Base):
    """Individual segment of multi-leg journey."""
    __tablename__ = "route_legs"
    
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=False)
    carrier_id = Column(Integer, ForeignKey("carriers.id"), nullable=False)
    leg_order = Column(Integer, nullable=False)  # 1, 2, 3, etc.
    
    origin_point_id = Column(Integer, ForeignKey("transit_points.id"))
    destination_point_id = Column(Integer, ForeignKey("transit_points.id"))
    
    origin_address = Column(Text)
    destination_address = Column(Text)
    
    transport_type = Column(Enum(TransportType), nullable=False)
    distance_km = Column(Float)
    estimated_duration_hours = Column(Float)
    estimated_cost = Column(Float)
    
    booking_required = Column(Boolean, default=False)
    api_booking_available = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    route = relationship("Route", back_populates="legs")
    carrier = relationship("Carrier", back_populates="route_legs")
    origin_point = relationship("TransitPoint", foreign_keys=[origin_point_id], back_populates="origin_legs")
    destination_point = relationship("TransitPoint", foreign_keys=[destination_point_id], back_populates="destination_legs")
    leg_statuses = relationship("DeliveryLegStatus", back_populates="leg")


class Delivery(Base):
    """End-to-end delivery request."""
    __tablename__ = "deliveries"
    
    id = Column(Integer, primary_key=True, index=True)
    tracking_number = Column(String(100), unique=True, index=True, nullable=False)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    package_id = Column(Integer, ForeignKey("packages.id"), nullable=False)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=False)
    
    status = Column(Enum(DeliveryStatus), default=DeliveryStatus.PENDING)
    
    sender_name = Column(String(255))
    sender_phone = Column(String(50))
    sender_address = Column(Text)
    
    recipient_name = Column(String(255), nullable=False)
    recipient_phone = Column(String(50), nullable=False)
    recipient_address = Column(Text, nullable=False)
    
    total_cost = Column(Float, nullable=False)
    currency = Column(String(3), default="XOF")
    payment_status = Column(String(50), default="pending")
    
    estimated_delivery_date = Column(DateTime(timezone=True))
    actual_delivery_date = Column(DateTime(timezone=True))
    
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="deliveries")
    package = relationship("Package", back_populates="deliveries")
    route = relationship("Route", back_populates="deliveries")
    leg_statuses = relationship("DeliveryLegStatus", back_populates="delivery", order_by="DeliveryLegStatus.timestamp")


class DeliveryLegStatus(Base):
    """Tracking for each leg of the delivery."""
    __tablename__ = "delivery_leg_statuses"
    
    id = Column(Integer, primary_key=True, index=True)
    delivery_id = Column(Integer, ForeignKey("deliveries.id"), nullable=False)
    leg_id = Column(Integer, ForeignKey("route_legs.id"), nullable=False)
    
    status = Column(Enum(LegStatus), default=LegStatus.PENDING)
    
    current_location = Column(Text)
    current_lat = Column(Float)
    current_lng = Column(Float)
    
    notes = Column(Text)
    image_url = Column(String(500))  # For OCR scanned waybills/receipts
    
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    updated_by = Column(String(100))  # "api", "manual", "ocr"
    
    # Relationships
    delivery = relationship("Delivery", back_populates="leg_statuses")
    leg = relationship("RouteLeg", back_populates="leg_statuses")
