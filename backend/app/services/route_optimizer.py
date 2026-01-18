from typing import List, Tuple, Optional
from sqlalchemy.orm import Session
from app.models import Carrier, TransitPoint, Route, RouteLeg, Package, TransportType
import math


class RouteOptimizer:
    """
    Core routing algorithm for multi-leg delivery optimization.
    Uses graph-based search to find optimal routes considering cost, time, and carrier availability.
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def suggest_routes(
        self, 
        origin: str, 
        destination: str, 
        package: Package,
        preference: str = "balanced"
    ) -> List[Route]:
        """
        Generate top 3 route suggestions based on preferences.
        
        Args:
            origin: Origin address or coordinates
            destination: Destination address or coordinates
            package: Package details
            preference: Route preference - "fast", "cheap", or "balanced"
        
        Returns:
            List of up to 3 optimized routes
        """
        # For prototype, we'll create sample routes
        # In production, this would use a graph algorithm with real transit points
        
        # Parse addresses to get coordinates (simplified for prototype)
        origin_coords = self._geocode_address(origin)
        dest_coords = self._geocode_address(destination)
        
        # Get available carriers
        carriers = self.db.query(Carrier).filter(Carrier.is_active == True).all()
        
        # Get transit points
        transit_points = self.db.query(TransitPoint).filter(TransitPoint.is_active == True).all()
        
        # Generate route options
        routes = []
        
        # Route 1: Express (fastest, using motorbike + courier)
        route1 = self._create_express_route(
            origin, destination, origin_coords, dest_coords, package, carriers, transit_points
        )
        if route1:
            routes.append(route1)
        
        # Route 2: Standard (balanced, using bus + local delivery)
        route2 = self._create_standard_route(
            origin, destination, origin_coords, dest_coords, package, carriers, transit_points
        )
        if route2:
            routes.append(route2)
        
        # Route 3: Economy (cheapest, using bus only)
        route3 = self._create_economy_route(
            origin, destination, origin_coords, dest_coords, package, carriers, transit_points
        )
        if route3:
            routes.append(route3)
        
        # Sort based on preference
        if preference == "fast":
            routes.sort(key=lambda r: r.estimated_duration_hours)
        elif preference == "cheap":
            routes.sort(key=lambda r: r.estimated_cost)
        else:  # balanced
            routes.sort(key=lambda r: (r.estimated_cost * 0.5 + r.estimated_duration_hours * 10))
        
        return routes[:3]
    
    def _geocode_address(self, address: str) -> Tuple[float, float]:
        """
        Convert address to coordinates.
        In production, use a geocoding service like Google Maps or Nominatim.
        For prototype, return sample coordinates based on city names.
        """
        # Sample coordinates for major West African cities
        city_coords = {
            "lagos": (6.5244, 3.3792),
            "accra": (5.6037, -0.1870),
            "dakar": (14.7167, -17.4677),
            "abidjan": (5.3600, -4.0083),
            "cotonou": (6.3654, 2.4183),
            "lome": (6.1256, 1.2318),
            "ouagadougou": (12.3714, -1.5197),
            "bamako": (12.6392, -8.0029),
        }
        
        address_lower = address.lower()
        for city, coords in city_coords.items():
            if city in address_lower:
                return coords
        
        # Default coordinates if city not found
        return (6.0, 1.0)
    
    def _calculate_distance(self, coords1: Tuple[float, float], coords2: Tuple[float, float]) -> float:
        """
        Calculate distance between two coordinates using Haversine formula.
        Returns distance in kilometers.
        """
        lat1, lon1 = coords1
        lat2, lon2 = coords2
        
        R = 6371  # Earth's radius in kilometers
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = (math.sin(dlat / 2) ** 2 + 
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
             math.sin(dlon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c
    
    def _create_express_route(
        self, origin: str, destination: str, 
        origin_coords: Tuple[float, float], dest_coords: Tuple[float, float],
        package: Package, carriers: List[Carrier], transit_points: List[TransitPoint]
    ) -> Optional[Route]:
        """Create an express route using fastest carriers."""
        
        total_distance = self._calculate_distance(origin_coords, dest_coords)
        
        # Create route
        route = Route(
            origin_address=origin,
            origin_lat=origin_coords[0],
            origin_lng=origin_coords[1],
            destination_address=destination,
            destination_lat=dest_coords[0],
            destination_lng=dest_coords[1],
            total_distance_km=total_distance,
            estimated_duration_hours=total_distance / 60,  # Assuming 60 km/h average
            estimated_cost=total_distance * 150,  # 150 XOF per km for express
            currency="XOF",
            route_type="express"
        )
        
        self.db.add(route)
        self.db.flush()  # Get route ID
        
        # Get motorbike/courier carriers
        fast_carriers = [c for c in carriers if c.type in [TransportType.MOTORBIKE, TransportType.COURIER]]
        if not fast_carriers:
            return None
        
        carrier = fast_carriers[0]
        
        # Create single or two-leg route (pickup + delivery)
        if total_distance < 50:
            # Direct delivery
            leg = RouteLeg(
                route_id=route.id,
                carrier_id=carrier.id,
                leg_order=1,
                origin_address=origin,
                destination_address=destination,
                transport_type=carrier.type,
                distance_km=total_distance,
                estimated_duration_hours=total_distance / 60,
                estimated_cost=route.estimated_cost,
                api_booking_available=carrier.api_enabled
            )
            self.db.add(leg)
        else:
            # Multi-leg with transit point
            mid_distance = total_distance / 2
            leg1 = RouteLeg(
                route_id=route.id,
                carrier_id=carrier.id,
                leg_order=1,
                origin_address=origin,
                destination_address="Transit Hub",
                transport_type=carrier.type,
                distance_km=mid_distance,
                estimated_duration_hours=mid_distance / 60,
                estimated_cost=route.estimated_cost * 0.5,
                api_booking_available=carrier.api_enabled
            )
            leg2 = RouteLeg(
                route_id=route.id,
                carrier_id=carrier.id,
                leg_order=2,
                origin_address="Transit Hub",
                destination_address=destination,
                transport_type=carrier.type,
                distance_km=mid_distance,
                estimated_duration_hours=mid_distance / 60,
                estimated_cost=route.estimated_cost * 0.5,
                api_booking_available=carrier.api_enabled
            )
            self.db.add(leg1)
            self.db.add(leg2)
        
        return route
    
    def _create_standard_route(
        self, origin: str, destination: str,
        origin_coords: Tuple[float, float], dest_coords: Tuple[float, float],
        package: Package, carriers: List[Carrier], transit_points: List[TransitPoint]
    ) -> Optional[Route]:
        """Create a standard route using buses and local delivery."""
        
        total_distance = self._calculate_distance(origin_coords, dest_coords)
        
        route = Route(
            origin_address=origin,
            origin_lat=origin_coords[0],
            origin_lng=origin_coords[1],
            destination_address=destination,
            destination_lat=dest_coords[0],
            destination_lng=dest_coords[1],
            total_distance_km=total_distance,
            estimated_duration_hours=total_distance / 40 + 4,  # Bus speed + waiting time
            estimated_cost=total_distance * 80,  # 80 XOF per km for standard
            currency="XOF",
            route_type="standard"
        )
        
        self.db.add(route)
        self.db.flush()
        
        # Get carriers
        bus_carriers = [c for c in carriers if c.type == TransportType.BUS]
        motorbike_carriers = [c for c in carriers if c.type == TransportType.MOTORBIKE]
        
        if not bus_carriers or not motorbike_carriers:
            return None
        
        # Leg 1: Local pickup
        leg1 = RouteLeg(
            route_id=route.id,
            carrier_id=motorbike_carriers[0].id,
            leg_order=1,
            origin_address=origin,
            destination_address="Bus Station",
            transport_type=TransportType.MOTORBIKE,
            distance_km=5,
            estimated_duration_hours=0.25,
            estimated_cost=500,
            api_booking_available=motorbike_carriers[0].api_enabled
        )
        
        # Leg 2: Bus transport
        leg2 = RouteLeg(
            route_id=route.id,
            carrier_id=bus_carriers[0].id,
            leg_order=2,
            origin_address="Bus Station",
            destination_address="Destination Bus Station",
            transport_type=TransportType.BUS,
            distance_km=total_distance - 10,
            estimated_duration_hours=total_distance / 40,
            estimated_cost=route.estimated_cost - 1000,
            booking_required=True,
            api_booking_available=False
        )
        
        # Leg 3: Last-mile delivery
        leg3 = RouteLeg(
            route_id=route.id,
            carrier_id=motorbike_carriers[0].id,
            leg_order=3,
            origin_address="Destination Bus Station",
            destination_address=destination,
            transport_type=TransportType.MOTORBIKE,
            distance_km=5,
            estimated_duration_hours=0.25,
            estimated_cost=500,
            api_booking_available=motorbike_carriers[0].api_enabled
        )
        
        self.db.add_all([leg1, leg2, leg3])
        return route
    
    def _create_economy_route(
        self, origin: str, destination: str,
        origin_coords: Tuple[float, float], dest_coords: Tuple[float, float],
        package: Package, carriers: List[Carrier], transit_points: List[TransitPoint]
    ) -> Optional[Route]:
        """Create an economy route using only buses."""
        
        total_distance = self._calculate_distance(origin_coords, dest_coords)
        
        route = Route(
            origin_address=origin,
            origin_lat=origin_coords[0],
            origin_lng=origin_coords[1],
            destination_address=destination,
            destination_lat=dest_coords[0],
            destination_lng=dest_coords[1],
            total_distance_km=total_distance,
            estimated_duration_hours=total_distance / 35 + 6,  # Slower + more waiting
            estimated_cost=total_distance * 50,  # 50 XOF per km for economy
            currency="XOF",
            route_type="economy"
        )
        
        self.db.add(route)
        self.db.flush()
        
        bus_carriers = [c for c in carriers if c.type == TransportType.BUS]
        if not bus_carriers:
            return None
        
        # Single bus leg (customer drops off and picks up)
        leg = RouteLeg(
            route_id=route.id,
            carrier_id=bus_carriers[0].id,
            leg_order=1,
            origin_address=origin,
            destination_address=destination,
            transport_type=TransportType.BUS,
            distance_km=total_distance,
            estimated_duration_hours=route.estimated_duration_hours,
            estimated_cost=route.estimated_cost,
            booking_required=True,
            api_booking_available=False
        )
        
        self.db.add(leg)
        return route
