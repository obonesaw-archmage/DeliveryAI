import axios from 'axios'

const apiClient = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
    headers: {
        'Content-Type': 'application/json',
    },
})

// Request interceptor for adding auth token
apiClient.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token')
        if (token) {
            config.headers.Authorization = `Bearer ${token}`
        }
        return config
    },
    (error) => Promise.reject(error)
)

// Response interceptor for error handling
apiClient.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Handle unauthorized access
            localStorage.removeItem('token')
            window.location.href = '/login'
        }
        return Promise.reject(error)
    }
)

export default {
    // Route APIs
    suggestRoutes(data) {
        return apiClient.post('/api/routes/suggest', data)
    },

    getRoute(routeId) {
        return apiClient.get(`/api/routes/${routeId}`)
    },

    // Delivery APIs
    createDelivery(data) {
        return apiClient.post('/api/deliveries', data)
    },

    getDelivery(deliveryId) {
        return apiClient.get(`/api/deliveries/${deliveryId}`)
    },

    listDeliveries(skip = 0, limit = 100) {
        return apiClient.get('/api/deliveries', { params: { skip, limit } })
    },

    trackDelivery(deliveryId) {
        return apiClient.get(`/api/deliveries/${deliveryId}/track`)
    },

    updateDeliveryStatus(deliveryId, statusData) {
        return apiClient.put(`/api/deliveries/${deliveryId}/status`, statusData)
    },

    // Carrier APIs
    listCarriers(country = null, transportType = null) {
        return apiClient.get('/api/carriers', {
            params: { country, transport_type: transportType }
        })
    },

    getCarrier(carrierId) {
        return apiClient.get(`/api/carriers/${carrierId}`)
    },

    // Transit Point APIs
    listTransitPoints(country = null, city = null, pointType = null) {
        return apiClient.get('/api/transit-points', {
            params: { country, city, point_type: pointType }
        })
    },
}
