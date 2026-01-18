# DeliveryAI - Pan-African Logistics Platform

A scalable, modular delivery platform connecting local and international carriers for inter-state parcel delivery across West Africa.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688.svg)](https://fastapi.tiangolo.com)
[![Vue](https://img.shields.io/badge/Vue-3.4-brightgreen.svg)](https://vuejs.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue.svg)](https://www.postgresql.org/)

## 🌍 Overview

DeliveryAI enables end-to-end route planning combining national API-connected couriers (Uber, Gozem) and international bus routes with manual ticketing. The platform suggests optimized multi-leg routes based on cost, delivery time, and carrier availability.

### Key Features

- **Multi-Leg Route Optimization**: Intelligent routing across different transport types (motorbike, bus, courier)
- **Hybrid Carrier Integration**: Support for both API-enabled carriers and manual carriers with waybill generation
- **Real-Time Tracking**: Live updates when APIs available, manual status updates via OCR parsing
- **Merchant Dashboard**: Create, track, and manage deliveries with pricing estimates and analytics
- **Multi-Language**: French and English interface
- **E-Commerce Ready**: Clean, well-documented REST API for easy integration

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- (Optional) Node.js 18+ and Python 3.11+ for local development

### Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd DeliveryAI
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```

3. **Start all services**
   ```bash
   docker-compose up -d
   ```

4. **Seed the database** (first time only)
   ```bash
   docker-compose exec backend python -m app.seed_data
   ```

5. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Local Development

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Seed database
python -m app.seed_data

# Start server
uvicorn app.main:app --reload
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 📊 Architecture

\`\`\`mermaid
graph TB
    A[Vue.js Frontend] -->|REST API| B[FastAPI Backend]
    B -->|ORM| C[PostgreSQL Database]
    B -->|Cache| D[Redis]
    B -->|External APIs| E[Uber/Gozem APIs]
    B -->|Generate Waybills| F[Manual Carriers]
    
    subgraph "Delivery Flow"
        G[Route Optimizer] --> H[Multi-leg Routes]
        H --> I[Carrier Selection]
        I --> J[Booking/Waybill]
    end
    
    B --> G
\`\`\`

### Technology Stack

**Backend:**
- FastAPI (Python web framework)
- PostgreSQL (relational database)
- SQLAlchemy (ORM)
- Alembic (database migrations)
- Redis (caching & real-time features)

**Frontend:**
- Vue 3 (composition API)
- Vite (build tool)
- TailwindCSS (styling)
- Vue Router (routing)
- Pinia (state management)
- Vue I18n (internationalization)

## 🗺️ Data Model

Key entities:

- **Carrier**: Delivery service providers (type, API availability, coverage)
- **TransitPoint**: Hubs, bus stations, drop-off locations
- **Route**: Multi-leg delivery paths with cost/time estimates
- **RouteLeg**: Individual segments of journey (origin, destination, carrier, transport type)
- **Delivery**: End-to-end delivery requests with tracking
- **DeliveryLegStatus**: Granular tracking for each route leg

## 🔌 API Endpoints

### Routes

- `POST /api/routes/suggest` - Get optimized multi-leg route suggestions
- `GET /api/routes/{route_id}` - Get route details

### Deliveries

- `POST /api/deliveries` - Create new delivery
- `GET /api/deliveries/{delivery_id}` - Get delivery details
- `GET /api/deliveries/{delivery_id}/track` - Track delivery with leg statuses
- `PUT /api/deliveries/{delivery_id}/status` - Update status (manual/OCR)
- `GET /api/deliveries` - List all deliveries (paginated)

### Carriers

- `GET /api/carriers` - List carriers (filter by country/type)
- `GET /api/carriers/{carrier_id}` - Get carrier details
- `POST /api/carriers/{carrier_id}/book` - Book with API or generate waybill

### Transit Points

- `GET /api/transit-points` - List transit hubs/stations
- `POST /api/transit-points` - Create transit point (admin)

Full API documentation: http://localhost:8000/docs

## 🌐 Sample Workflow

1. **Merchant creates delivery request**
   - Enter package details (weight, dimensions, category)
   - Specify origin and destination (e.g., Lagos → Accra)
   
2. **System suggests routes**
   - Express: Fast delivery via courier (€€€)
   - Standard: Bus + local delivery (€€)
   - Economy: Bus only (€)
   
3. **Merchant selects route**
   - Reviews leg-by-leg breakdown
   - Sees cost, duration, carriers involved
   
4. **Delivery created**
   - Tracking number generated
   - Initial leg statuses created
   - API bookings made or waybills generated
   
5. **Tracking updates**
   - Automatic updates from carrier APIs
   - Manual updates for non-API carriers
   - Customer views progress in real-time

## 🧪 Testing

### Backend Tests

```bash
cd backend
python -m pytest tests/ -v
```

### Manual Testing

1. Create a delivery from Lagos to Accra
2. Verify 3 route options are presented
3. Select a route and complete recipient details
4. Track the delivery using the tracking number
5. Verify the timeline shows all route legs

## 📖 Demo Credentials

**Merchant Account:**
- Email: `merchant@deliveryai.com`
- Password: `password123`

## 📝 Sample Data

The seed script (`app/seed_data.py`) creates:
- 7 carriers across West Africa
- 8 transit points in major cities (Lagos, Accra, Dakar, etc.)
- Demo merchant user

### Sample Carriers:
- QuickBike Lagos (Motorbike, API-enabled, Nigeria)
- Gozem Express (Motorbike, API-enabled, Benin/Togo)
- ABC Transport (Bus, Manual, Nigeria/Benin/Ghana)
- GIG Logistics (Courier, API-enabled, Nigeria)
- DHL West Africa (Courier, API-enabled, Regional)

## 🔧 Configuration

Key environment variables (`.env`):

```env
DATABASE_URL=postgresql://user:pass@host/db
REDIS_HOST=localhost
SECRET_KEY=your-secret-key
UBER_API_KEY=your-uber-key
GOZEM_API_KEY=your-gozem-key
```

## 🚀 Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for production deployment guide.

## 🔗 E-Commerce Integration

See [docs/INTEGRATION.md](docs/INTEGRATION.md) for integration guide.

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a pull request.

## 📧 Support

For support, email support@deliveryai.com or open an issue.

---

**Built with ❤️ for Africa by Africa**
