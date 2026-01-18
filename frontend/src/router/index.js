import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import DeliveryCreate from '../views/DeliveryCreate.vue'
import DeliveryTrack from '../views/DeliveryTrack.vue'

const routes = [
    {
        path: '/',
        name: 'Dashboard',
        component: Dashboard,
        meta: { title: 'Dashboard - DeliveryAI' }
    },
    {
        path: '/create',
        name: 'CreateDelivery',
        component: DeliveryCreate,
        meta: { title: 'Create Delivery - DeliveryAI' }
    },
    {
        path: '/track',
        name: 'TrackDelivery',
        component: DeliveryTrack,
        meta: { title: 'Track Delivery - DeliveryAI' }
    },
    {
        path: '/track/:trackingNumber',
        name: 'TrackDeliveryWithNumber',
        component: DeliveryTrack,
        meta: { title: 'Track Delivery - DeliveryAI' }
    }
]

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes
})

// Update page title on route change
router.beforeEach((to, from, next) => {
    document.title = to.meta.title || 'DeliveryAI'
    next()
})

export default router
