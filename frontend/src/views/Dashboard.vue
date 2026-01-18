<template>
  <div class="dashboard">
    <h1 class="text-3xl font-bold mb-8">{{ $t('dashboard.welcome') }}</h1>
    
    <!-- Stats Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
      <div class="card">
        <div class="text-sm text-gray-600 mb-1">{{ $t('dashboard.activeDeliveries') }}</div>
        <div class="text-3xl font-bold text-primary-600">{{ activeDeliveries }}</div>
      </div>
      <div class="card">
        <div class="text-sm text-gray-600 mb-1">{{ $t('dashboard.totalDeliveries') }}</div>
        <div class="text-3xl font-bold text-gray-800">{{ totalDeliveries }}</div>
      </div>
      <div class="card">
        <div class="text-sm text-gray-600 mb-1">{{ $t('dashboard.avgDeliveryTime') }}</div>
        <div class="text-3xl font-bold text-gray-800">{{ avgDeliveryTime }}h</div>
      </div>
      <div class="card">
        <div class="text-sm text-gray-600 mb-1">{{ $t('dashboard.totalRevenue') }}</div>
        <div class="text-3xl font-bold text-green-600">{{ totalRevenue }} XOF</div>
      </div>
    </div>

    <!-- Recent Deliveries -->
    <div class="card">
      <div class="flex justify-between items-center mb-6">
        <h2 class="text-2xl font-semibold">{{ $t('dashboard.recentDeliveries') }}</h2>
        <router-link to="/create" class="btn-primary">
          + {{ $t('nav.createDelivery') }}
        </router-link>
      </div>

      <div v-if="loading" class="text-center py-8">
        <div class="text-gray-500">{{ $t('common.loading') }}</div>
      </div>

      <div v-else-if="deliveries.length === 0" class="text-center py-8">
        <p class="text-gray-500">No deliveries yet. Create your first delivery!</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
          <thead class="bg-gray-50">
            <tr>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                {{ $t('tracking.trackingNumber') }}
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                Recipient
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                {{ $t('tracking.status') }}
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                {{ $t('createDelivery.cost') }}
              </th>
              <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                Actions
              </th>
            </tr>
          </thead>
          <tbody class="bg-white divide-y divide-gray-200">
            <tr v-for="delivery in deliveries" :key="delivery.id">
              <td class="px-6 py-4 whitespace-nowrap text-sm font-medium text-primary-600">
                {{ delivery.tracking_number }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ delivery.recipient_name }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap">
                <span :class="getStatusClass(delivery.status)" class="px-2 py-1 text-xs rounded-full">
                  {{ $t(`tracking.${delivery.status}`) }}
                </span>
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                {{ delivery.total_cost }} {{ delivery.currency }}
              </td>
              <td class="px-6 py-4 whitespace-nowrap text-sm">
                <router-link :to="`/track/${delivery.tracking_number}`" class="text-primary-600 hover:text-primary-800">
                  {{ $t('nav.track') }}
                </router-link>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../services/api'

const deliveries = ref([])
const loading = ref(true)
const activeDeliveries = ref(0)
const totalDeliveries = ref(0)
const avgDeliveryTime = ref(0)
const totalRevenue = ref(0)

const loadDeliveries = async () => {
  try {
    loading.value = true
    const response = await api.listDeliveries(0, 10)
    deliveries.value = response.data
    
    // Calculate stats
    totalDeliveries.value = deliveries.value.length
    activeDeliveries.value = deliveries.value.filter(d => d.status === 'in_transit').length
    totalRevenue.value = deliveries.value.reduce((sum, d) => sum + d.total_cost, 0)
    avgDeliveryTime.value = 48 // Mock value
  } catch (error) {
    console.error('Error loading deliveries:', error)
  } finally {
    loading.value = false
  }
}

const getStatusClass = (status) => {
  const classes = {
    'pending': 'bg-yellow-100 text-yellow-800',
    'confirmed': 'bg-blue-100 text-blue-800',
    'in_transit': 'bg-purple-100 text-purple-800',
    'delivered': 'bg-green-100 text-green-800',
    'failed': 'bg-red-100 text-red-800',
    'cancelled': 'bg-gray-100 text-gray-800'
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

onMounted(() => {
  loadDeliveries()
})
</script>
