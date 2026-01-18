# DeliveryAI API Documentation

Complete REST API reference for the DeliveryAI platform.

## Base URL

```
Development: http://localhost:8000
Production: https://api.deliveryai.com
```

All endpoints are prefixed with `/api`.

## Authentication

Currently, the API operates without authentication for development. In production, use JWT tokens:

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" https://api.deliveryai.com/api/endpoint
```

---

## Routes API

### Suggest Multi-Leg Routes

Generate optimized delivery routes based on origin, destination, and package details.

**Endpoint:** `POST /api/routes/suggest`

**Request Body:**
```json
{
  "origin": "Lagos, Nigeria",
  "destination": "Accra, Ghana",
  "package": {
    "weight_kg": 5.0,
    "length_cm": 30,
    "width_cm": 20,
    "height_cm": 10,
    "category": "electronics",
    "fragile": true
  },
  "preference": "balanced"
}
```

**Parameters:**
- `origin` (string, required): Origin address
- `destination` (string, required): Destination address
- `package` (object, required): Package details
  - `weight_kg` (float, required): Package weight
  - `category` (string): Package category
  - `fragile` (boolean): Is package fragile
- `preference` (string): Route preference - "fast", "cheap", or "balanced" (default)

**Response:**
```json
{
  "routes": [
    {
      "id": 1,
      "origin_address": "Lagos, Nigeria",
      "destination_address": "Accra, Ghana",
      "total_distance_km": 345.2,
      "estimated_duration_hours": 8.5,
      "estimated_cost": 15000,
      "currency": "XOF",
      "route_type": "express",
      "legs": [
        {
          "id": 1,
          "leg_order": 1,
          "origin_address": "Lagos",
          "destination_address": "Transit Hub",
          "transport_type": "motorbike",
          "distance_km": 5.0,
          "estimated_duration_hours": 0.25,
          "estimated_cost": 500,
          "carrier": {
            "id": 1,
            "name": "QuickBike Lagos",
            "type": "motorbike"
          }
        }
      ]
    }
  ],
  "message": "Found 3 route options"
}
```

**Example cURL:**
```bash
curl -X POST http://localhost:8000/api/routes/suggest \
  -H "Content-Type: application/json" \
  -d '{
    "origin": "Lagos, Nigeria",
    "destination": "Accra, Ghana",
    "package": {"weight_kg": 5.0},
    "preference": "balanced"
  }'
```

**Example Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/routes/suggest",
    json={
        "origin": "Lagos, Nigeria",
        "destination": "Accra, Ghana",
        "package": {"weight_kg": 5.0},
        "preference": "balanced"
    }
)
routes = response.json()["routes"]
```

---

## Deliveries API

### Create Delivery

Register a new delivery request.

**Endpoint:** `POST /api/deliveries`

**Request Body:**
```json
{
  "route_id": 1,
  "package": {
    "weight_kg": 5.0,
    "category": "electronics"
  },
  "recipient_name": "John Doe",
  "recipient_phone": "+233 20 123 4567",
  "recipient_address": "123 Main St, Accra, Ghana",
  "sender_name": "Jane Smith",
  "sender_phone": "+234 801 234 5678",
  "notes": "Handle with care"
}
```

**Response:**
```json
{
  "id": 1,
  "tracking_number": "DA20260117ABC12345",
  "status": "pending",
  "recipient_name": "John Doe",
  "total_cost": 15000,
  "currency": "XOF",
  "estimated_delivery_date": "2026-01-19T10:00:00Z",
  "created_at": "2026-01-17T02:00:00Z"
}
```

### Track Delivery

Get detailed tracking information with leg-by-leg status.

**Endpoint:** `GET /api/deliveries/{delivery_id}/track`

**Response:**
```json
{
  "delivery": {
    "id": 1,
    "tracking_number": "DA20260117ABC12345",
    "status": "in_transit",
    "recipient_name": "John Doe",
    "total_cost": 15000
  },
  "leg_statuses": [
    {
      "id": 1,
      "status": "completed",
      "current_location": "Lagos Transit Hub",
      "timestamp": "2026-01-17T10:00:00Z",
      "leg": {
        "leg_order": 1,
        "origin_address": "Lagos",
        "destination_address": "Transit Hub"
      }
    },
    {
      "id": 2,
      "status": "in_progress",
      "current_location": "En route to Accra",
      "timestamp": "2026-01-17T14:00:00Z"
    }
  ],
  "current_leg": {
    "leg_order": 2,
    "carrier": {"name": "ABC Transport"}
  },
  "progress_percentage": 50.0
}
```

### Update Delivery Status

Manually update delivery status (for non-API carriers or OCR updates).

**Endpoint:** `PUT /api/deliveries/{delivery_id}/status`

**Request Body:**
```json
{
  "delivery_id": 1,
  "leg_id": 2,
  "status": "in_progress",
  "current_location": "Cotonou, Benin",
  "current_lat": 6.3654,
  "current_lng": 2.4183,
  "notes": "Package cleared customs",
  "updated_by": "manual"
}
```

### List Deliveries

Get paginated list of all deliveries.

**Endpoint:** `GET /api/deliveries?skip=0&limit=100`

**Query Parameters:**
- `skip` (int): Number of records to skip (default: 0)
- `limit` (int): Maximum records to return (default: 100)

---

## Carriers API

### List Carriers

Get all available carriers with optional filters.

**Endpoint:** `GET /api/carriers?country=NG&transport_type=motorbike`

**Query Parameters:**
- `country` (string): Filter by ISO country code
- `transport_type` (string): Filter by transport type

**Response:**
```json
[
  {
    "id": 1,
    "name": "QuickBike Lagos",
    "type": "motorbike",
    "api_enabled": true,
    "countries_covered": ["NG"],
    "pricing_model": {
      "base": 500,
      "per_km": 150,
      "currency": "NGN"
    },
    "is_active": true
  }
]
```

### Book with Carrier

Create booking with external carrier or generate waybill.

**Endpoint:** `POST /api/carriers/{carrier_id}/book`

**Response (API-enabled carrier):**
```json
{
  "success": true,
  "tracking_id": "MOCK-QuickBike-12345",
  "estimated_pickup": "2026-01-17T10:00:00Z",
  "estimated_delivery": "2026-01-17T14:00:00Z"
}
```

**Response (Manual carrier):**
```json
{
  "success": true,
  "manual_booking_required": true,
  "waybill": "===== DELIVERYAI WAYBILL =====\\n...",
  "instructions": "Please print this waybill..."
}
```

---

## Transit Points API

### List Transit Points

Get all transit hubs and stations.

**Endpoint:** `GET /api/transit-points?country=NG&city=Lagos`

**Response:**
```json
[
  {
    "id": 1,
    "name": "Jibowu Motor Park",
    "latitude": 6.5027,
    "longitude": 3.3697,
    "country": "NG",
    "city": "Lagos",
    "point_type": "bus_station",
    "is_active": true
  }
]
```

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message description"
}
```

**Common HTTP Status Codes:**
- `200 OK`: Success
- `201 Created`: Resource created
- `400 Bad Request`: Invalid input
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

---

## Rate Limiting

Currently no rate limiting in development. Production will enforce:
- 100 requests per minute per IP
- 1000 requests per hour per API key

---

## Webhooks

For real-time delivery updates, you can configure webhooks (coming soon):

```json
{
  "event": "delivery.status_updated",
  "delivery_id": 1,
  "tracking_number": "DA20260117ABC12345",
  "status": "delivered",
  "timestamp": "2026-01-19T10:00:00Z"
}
```
