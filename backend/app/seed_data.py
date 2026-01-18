"""
Seed database with sample data for testing.
Run this after initial migration: python -m app.seed_data
"""
from app.database import SessionLocal, engine
from app.models import (
    Base, User, Carrier, TransitPoint, CarrierTransitPoint,
    TransportType
)
from passlib.context import CryptContext


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def seed_database():
    """Seed the database with initial data."""
    db = SessionLocal()
    
    try:
        # Create tables
        Base.metadata.create_all(bind=engine)
        
        # Check if data already exists
        if db.query(User).count() > 0:
            print("Database already seeded. Skipping...")
            return
        
        print("Seeding database...")
        
        # Create default user
        default_user = User(
            email="merchant@deliveryai.com",
            hashed_password=pwd_context.hash("password123"),
            full_name="Demo Merchant",
            phone="+234 801 234 5678",
            is_active=True,
            is_merchant=True
        )
        db.add(default_user)
        
        # Create carriers
        carriers = [
            Carrier(
                name="QuickBike Lagos",
                type=TransportType.MOTORBIKE,
                api_enabled=True,
                api_endpoint="https://api.quickbike.ng/v1",
                countries_covered=["NG"],
                pricing_model={"base": 500, "per_km": 150, "currency": "NGN"},
                description="Fast motorbike delivery within Lagos"
            ),
            Carrier(
                name="Gozem Express",
                type=TransportType.MOTORBIKE,
                api_enabled=True,
                api_endpoint="https://api.gozem.co/v1",
                countries_covered=["BJ", "TG"],
                pricing_model={"base": 500, "per_km": 100, "currency": "XOF"},
                description="Motorbike courier in Benin and Togo"
            ),
            Carrier(
                name="ABC Transport",
                type=TransportType.BUS,
                api_enabled=False,
                countries_covered=["NG", "BJ", "GH"],
                pricing_model={"base": 2000, "per_km": 50, "currency": "NGN"},
                description="Inter-state bus service"
            ),
            Carrier(
                name="GIG Logistics",
                type=TransportType.COURIER,
                api_enabled=True,
                api_endpoint="https://api.giglogistics.com/v1",
                countries_covered=["NG"],
                pricing_model={"base": 1000, "per_km": 80, "currency": "NGN"},
                description="Nationwide courier service in Nigeria"
            ),
            Carrier(
                name="DHL West Africa",
                type=TransportType.COURIER,
                api_enabled=True,
                api_endpoint="https://api.dhl.com/v1",
                countries_covered=["NG", "GH", "SN", "CI", "BJ", "TG", "BF", "ML"],
                pricing_model={"base": 5000, "per_km": 200, "currency": "USD"},
                description="International express delivery"
            ),
            Carrier(
                name="Ghana STC",
                type=TransportType.BUS,
                api_enabled=False,
                countries_covered=["GH"],
                pricing_model={"base": 1500, "per_km": 40, "currency": "GHS"},
                description="Ghana state transport corporation"
            ),
            Carrier(
                name="Dakar Dem Dikk",
                type=TransportType.BUS,
                api_enabled=False,
                countries_covered=["SN"],
                pricing_model={"base": 1000, "per_km": 35, "currency": "XOF"},
                description="Public transport in Dakar and Senegal"
            ),
        ]
        
        for carrier in carriers:
            db.add(carrier)
        
        db.flush()  # Get carrier IDs
        
        # Create transit points
        transit_points = [
            # Nigeria
            TransitPoint(
                name="Jibowu Motor Park",
                address="Jibowu, Yaba, Lagos",
                latitude=6.5027,
                longitude=3.3697,
                country="NG",
                city="Lagos",
                point_type="bus_station"
            ),
            TransitPoint(
                name="Murtala Muhammed Airport Hub",
                address="Airport Road, Ikeja, Lagos",
                latitude=6.5774,
                longitude=3.3212,
                country="NG",
                city="Lagos",
                point_type="hub"
            ),
            # Ghana
            TransitPoint(
                name="Accra Central Station",
                address="Ring Road Central, Accra",
                latitude=5.5600,
                longitude=-0.2050,
                country="GH",
                city="Accra",
                point_type="bus_station"
            ),
            TransitPoint(
                name="Kumasi Central Market Hub",
                address="Kejetia, Kumasi",
                latitude=6.6867,
                longitude=-1.6148,
                country="GH",
                city="Kumasi",
                point_type="hub"
            ),
            # Benin
            TransitPoint(
                name="Cotonou Dantokpa Station",
                address="Avenue Steinmetz, Cotonou",
                latitude=6.3570,
                longitude=2.4329,
                country="BJ",
                city="Cotonou",
                point_type="bus_station"
            ),
            # Togo
            TransitPoint(
                name="Lomé Grand Marché",
                address="Rue du Grand Marché, Lomé",
                latitude=6.1319,
                longitude=1.2223,
                country="TG",
                city="Lomé",
                point_type="bus_station"
            ),
            # Senegal
            TransitPoint(
                name="Dakar Gare Routière",
                address="Avenue Malick Sy, Dakar",
                latitude=14.6937,
                longitude=-17.4441,
                country="SN",
                city="Dakar",
                point_type="bus_station"
            ),
            # Côte d'Ivoire
            TransitPoint(
                name="Abidjan Adjamé Gare",
                address="Adjamé, Abidjan",
                latitude=5.3536,
                longitude=-4.0247,
                country="CI",
                city="Abidjan",
                point_type="bus_station"
            ),
        ]
        
        for point in transit_points:
            db.add(point)
        
        db.flush()  # Get transit point IDs
        
        # Link carriers to transit points
        # ABC Transport operates from all bus stations
        abc_carrier = [c for c in carriers if c.name == "ABC Transport"][0]
        for point in transit_points:
            if point.point_type == "bus_station":
                association = CarrierTransitPoint(
                    carrier_id=abc_carrier.id,
                    transit_point_id=point.id
                )
                db.add(association)
        
        db.commit()
        print("✅ Database seeded successfully!")
        print(f"   - Created {len(carriers)} carriers")
        print(f"   - Created {len(transit_points)} transit points")
        print(f"   - Created 1 demo merchant user")
        print("\n📧 Demo merchant login:")
        print("   Email: merchant@deliveryai.com")
        print("   Password: password123")
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
