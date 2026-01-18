from typing import Optional, Dict
from abc import ABC, abstractmethod
import httpx
from app.models import Carrier


class CarrierInterface(ABC):
    """Abstract interface for carrier integrations."""
    
    @abstractmethod
    async def book_delivery(self, delivery_data: Dict) -> Dict:
        """Book a delivery with the carrier."""
        pass
    
    @abstractmethod
    async def track_delivery(self, tracking_id: str) -> Dict:
        """Get tracking information from the carrier."""
        pass
    
    @abstractmethod
    async def cancel_delivery(self, tracking_id: str) -> bool:
        """Cancel a delivery."""
        pass


class UberCarrierAPI(CarrierInterface):
    """Integration with Uber delivery API."""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.uber.com/v1/deliveries"
    
    async def book_delivery(self, delivery_data: Dict) -> Dict:
        """Book delivery via Uber API."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/create",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=delivery_data
            )
            return response.json()
    
    async def track_delivery(self, tracking_id: str) -> Dict:
        """Track Uber delivery."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/{tracking_id}",
                headers={"Authorization": f"Bearer {self.api_key}"}
            )
            return response.json()
    
    async def cancel_delivery(self, tracking_id: str) -> bool:
        """Cancel Uber delivery."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/{tracking_id}/cancel",
                headers={"Authorization": f"Bearer {self.api_key}"}
            )
            return response.status_code == 200


class GozemCarrierAPI(CarrierInterface):
    """Integration with Gozem delivery API."""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.gozem.co/v1/deliveries"
    
    async def book_delivery(self, delivery_data: Dict) -> Dict:
        """Book delivery via Gozem API."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}",
                headers={"X-API-Key": self.api_key},
                json=delivery_data
            )
            return response.json()
    
    async def track_delivery(self, tracking_id: str) -> Dict:
        """Track Gozem delivery."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/{tracking_id}",
                headers={"X-API-Key": self.api_key}
            )
            return response.json()
    
    async def cancel_delivery(self, tracking_id: str) -> bool:
        """Cancel Gozem delivery."""
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"{self.base_url}/{tracking_id}",
                headers={"X-API-Key": self.api_key}
            )
            return response.status_code == 200


class MockCarrierAPI(CarrierInterface):
    """Mock carrier API for testing and prototype."""
    
    def __init__(self, carrier_name: str):
        self.carrier_name = carrier_name
    
    async def book_delivery(self, delivery_data: Dict) -> Dict:
        """Mock booking response."""
        return {
            "success": True,
            "tracking_id": f"MOCK-{self.carrier_name}-{delivery_data.get('id', '12345')}",
            "estimated_pickup": "2026-01-17T10:00:00Z",
            "estimated_delivery": "2026-01-17T14:00:00Z",
            "cost": delivery_data.get("estimated_cost", 5000),
            "currency": "XOF"
        }
    
    async def track_delivery(self, tracking_id: str) -> Dict:
        """Mock tracking response."""
        return {
            "tracking_id": tracking_id,
            "status": "in_transit",
            "current_location": "En route",
            "latitude": 6.5244,
            "longitude": 3.3792,
            "last_update": "2026-01-17T12:30:00Z"
        }
    
    async def cancel_delivery(self, tracking_id: str) -> bool:
        """Mock cancellation."""
        return True


class ManualCarrier:
    """Handler for manual carriers (bus companies without APIs)."""
    
    @staticmethod
    def generate_waybill(delivery_data: Dict) -> str:
        """
        Generate a waybill document for manual carriers.
        In production, this would create a PDF with QR code.
        """
        waybill = f"""
        ===================================
        DELIVERYAI WAYBILL
        ===================================
        
        Tracking Number: {delivery_data.get('tracking_number')}
        Date: {delivery_data.get('date')}
        
        FROM:
        {delivery_data.get('sender_name')}
        {delivery_data.get('sender_address')}
        {delivery_data.get('sender_phone')}
        
        TO:
        {delivery_data.get('recipient_name')}
        {delivery_data.get('recipient_address')}
        {delivery_data.get('recipient_phone')}
        
        PACKAGE DETAILS:
        Weight: {delivery_data.get('weight')} kg
        Dimensions: {delivery_data.get('dimensions')}
        Category: {delivery_data.get('category')}
        
        CARRIER: {delivery_data.get('carrier_name')}
        Route: {delivery_data.get('route')}
        
        Cost: {delivery_data.get('cost')} {delivery_data.get('currency')}
        
        QR Code: [QR_CODE_HERE]
        
        ===================================
        """
        return waybill


class CarrierIntegrationService:
    """Service to manage all carrier integrations."""
    
    def __init__(self, carrier: Carrier, api_key: Optional[str] = None):
        self.carrier = carrier
        self.api: Optional[CarrierInterface] = None
        
        if carrier.api_enabled and api_key:
            # Initialize appropriate API client
            if "uber" in carrier.name.lower():
                self.api = UberCarrierAPI(api_key)
            elif "gozem" in carrier.name.lower():
                self.api = GozemCarrierAPI(api_key)
            else:
                # Use mock for unknown API carriers
                self.api = MockCarrierAPI(carrier.name)
        else:
            # No API, use manual process
            self.api = None
    
    async def book(self, delivery_data: Dict) -> Dict:
        """Book delivery with carrier."""
        if self.api:
            return await self.api.book_delivery(delivery_data)
        else:
            # Generate manual waybill
            waybill = ManualCarrier.generate_waybill(delivery_data)
            return {
                "success": True,
                "waybill": waybill,
                "manual_booking_required": True,
                "instructions": f"Please print this waybill and present it to {self.carrier.name}"
            }
    
    async def track(self, tracking_id: str) -> Dict:
        """Track delivery with carrier."""
        if self.api:
            return await self.api.track_delivery(tracking_id)
        else:
            return {
                "tracking_id": tracking_id,
                "manual_tracking": True,
                "message": "Please update status manually or via OCR scan"
            }
    
    async def cancel(self, tracking_id: str) -> bool:
        """Cancel delivery with carrier."""
        if self.api:
            return await self.api.cancel_delivery(tracking_id)
        else:
            return True  # Manual cancellation always succeeds
