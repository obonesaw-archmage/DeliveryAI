# E-Commerce Integration Guide

This guide explains how to integrate DeliveryAI into your e-commerce platform.

## Overview

DeliveryAI provides a REST API that can be integrated into any e-commerce platform to provide multi-carrier, multi-leg delivery options for your customers.

## Integration Steps

### 1. Get API Credentials

Contact DeliveryAI to obtain your API credentials:
- API Key
- Secret Key
- Base URL

### 2. Install SDK (Optional)

**Python:**
```bash
pip install deliveryai-sdk
```

**JavaScript/TypeScript:**
```bash
npm install deliveryai-sdk
```

### 3. Basic Integration Flow

```mermaid
sequenceDiagram
    participant C as Customer
    participant E as E-commerce Site
    participant D as DeliveryAI API
    
    C->>E: Add items to cart
    C->>E: Proceed to checkout
    E->>D: GET /routes/suggest
    D->>E: Return route options
    E->>C: Display delivery options
    C->>E: Select delivery option
    E->>D: POST /deliveries
    D->>E: Return tracking number
    E->>C: Order confirmation
```

### 4. Implementation Example

#### Step 1: Get Delivery Options

When customerreaches checkout, call the route suggestion API:

**Python:**
```python
import requests

def get_delivery_options(origin, destination, package_weight):
    response = requests.post(
        "https://api.deliveryai.com/api/routes/suggest",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "origin": origin,
            "destination": destination,
            "package": {
                "weight_kg": package_weight
            },
            "preference": "balanced"
        }
    )
    
    routes = response.json()["routes"]
    return [
        {
            "id": route["id"],
            "name": route["route_type"],
            "price": route["estimated_cost"],
            "duration": route["estimated_duration_hours"]
        }
        for route in routes
    ]
```

**JavaScript:**
```javascript
async function getDeliveryOptions(origin, destination, packageWeight) {
  const response = await fetch('https://api.deliveryai.com/api/routes/suggest', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${API_KEY}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      origin,
      destination,
      package: { weight_kg: packageWeight },
      preference: 'balanced'
    })
  });
  
  const data = await response.json();
  return data.routes.map(route => ({
    id: route.id,
    name: route.route_type,
    price: route.estimated_cost,
    duration: route.estimated_duration_hours
  }));
}
```

#### Step 2: Display Options to Customer

Present the delivery options in your checkout UI:

```html
<div class="delivery-options">
  <h3>Select Delivery Method</h3>
  <div class="option" data-route-id="1">
    <input type="radio" name="delivery" value="1">
    <div class="option-details">
      <strong>Express Delivery</strong>
      <span>8 hours</span>
      <span class="price">15,000 XOF</span>
    </div>
  </div>
  <div class="option" data-route-id="2">
    <input type="radio" name="delivery" value="2">
    <div class="option-details">
      <strong>Standard Delivery</strong>
      <span>24 hours</span>
      <span class="price">8,000 XOF</span>
    </div>
  </div>
</div>
```

#### Step 3: Create Delivery

When customer confirms order:

**Python:**
```python
def create_delivery(route_id, order_data):
    response = requests.post(
        "https://api.deliveryai.com/api/deliveries",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "route_id": route_id,
            "package": {
                "weight_kg": order_data["weight"],
                "category": order_data["category"]
            },
            "recipient_name": order_data["customer_name"],
            "recipient_phone": order_data["customer_phone"],
            "recipient_address": order_data["shipping_address"],
            "notes": order_data.get("delivery_notes", "")
        }
    )
    
    delivery = response.json()
    return {
        "tracking_number": delivery["tracking_number"],
        "estimated_delivery": delivery["estimated_delivery_date"]
    }
```

#### Step 4: Track Delivery

Provide tracking to your customers:

```python
def get_tracking_info(delivery_id):
    response = requests.get(
        f"https://api.deliveryai.com/api/deliveries/{delivery_id}/track",
        headers={"Authorization": f"Bearer {API_KEY}"}
    )
    
    tracking = response.json()
    return {
        "status": tracking["delivery"]["status"],
        "progress": tracking["progress_percentage"],
        "current_location": tracking["current_leg"]["origin_address"] if tracking["current_leg"] else None,
        "legs": tracking["leg_statuses"]
    }
```

## Webhook Integration

### 1. Set Up Webhook Endpoint

Create an endpoint on your server to receive delivery updates:

```python
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/webhooks/deliveryai', methods=['POST'])
def delivery_webhook():
    data = request.json
    
    # Verify webhook signature
    if not verify_signature(request.headers.get('X-DeliveryAI-Signature')):
        return jsonify({"error": "Invalid signature"}), 401
    
    # Handle different event types
    if data['event'] == 'delivery.status_updated':
        update_order_status(
            order_id=data['metadata']['order_id'],
            status=data['status'],
            tracking_number=data['tracking_number']
        )
    
    return jsonify({"status": "received"}), 200
```

### 2. Register Webhook

Register your webhook URL with DeliveryAI:

```bash
curl -X POST https://api.deliveryai.com/api/webhooks \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "url": "https://your-store.com/webhooks/deliveryai",
    "events": ["delivery.status_updated", "delivery.delivered"]
  }'
```

## Common Integration Patterns

### WooCommerce Plugin

```php
<?php
class DeliveryAI_Shipping_Method extends WC_Shipping_Method {
    public function calculate_shipping($package = array()) {
        $origin = get_option('woocommerce_store_address');
        $destination = $package['destination'];
        $weight = WC()->cart->get_cart_contents_weight();
        
        $routes = $this->get_routes($origin, $destination, $weight);
        
        foreach ($routes as $route) {
            $this->add_rate(array(
                'id' => 'deliveryai_' . $route['id'],
                'label' => $route['name'],
                'cost' => $route['price']
            ));
        }
    }
}
```

### Shopify App

```javascript
// app/routes/webhooks.js
export const action = async ({ request }) => {
  const { topic, shop, session } = await authenticate.webhook(request);
  
  if (topic === "ORDERS_CREATE") {
    const order = await request.json();
    
    // Create delivery in DeliveryAI
    const delivery = await createDeliveryAI({
      routeId: order.shipping_line.route_id,
      recipient: order.shipping_address,
      package: { weight_kg: order.total_weight / 1000 }
    });
    
    // Update order with tracking
    await updateShopifyOrder(order.id, {
      tracking_number: delivery.tracking_number
    });
  }
};
```

## Error Handling

Always implement proper error handling:

```python
try:
    delivery = create_delivery(route_id, order_data)
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 400:
        # Invalid request - show error to user
        flash("Invalid delivery details. Please check and try again.")
    elif e.response.status_code == 404:
        # Route not found
        flash("Selected delivery route is no longer available.")
    else:
        # Server error - log and notify admin
        logger.error(f"DeliveryAI error: {e}")
        flash("Delivery service temporarily unavailable.")
except requests.exceptions.ConnectionError:
    # Network error
    flash("Unable to connect to delivery service. Please try again.")
```

## Testing

Use the sandbox environment for testing:

```python
API_BASE_URL = "https://sandbox.deliveryai.com"  # Test environment
# API_BASE_URL = "https://api.deliveryai.com"    # Production
```

## Support

- API Documentation: https://docs.deliveryai.com
- Integration Support: integrations@deliveryai.com
- Community Forum: https://community.deliveryai.com
