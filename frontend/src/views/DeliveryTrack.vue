<template>
  <div class="delivery-track">
    <h1 class="text-3xl font-bold mb-8">{{ $t('tracking.title') }}</h1>

    <!-- Tracking Number Input -->
    <div v-if="!trackingData" class="card max-w-2xl mx-auto">
      <h2 class="text-xl font-semibold mb-6">{{ $t('tracking.enterTracking') }}</h2>
      
      <div class="mb-4">
        <label class="block text-sm font-medium mb-2">{{ $t('tracking.trackingNumber') }}</label>
        <input v-model="trackingNumber" type="text" class="input-field" placeholder="DA20260117XXXX" @keyup.enter="trackDelivery" />
      </div>

      <button @click="trackDelivery" :disabled="loading" class="btn-primary w-full">
        {{ loading ? $t('common.loading') : $t('tracking.track') }}
      </button>
    </div>

    <!-- Tracking Results -->
    <div v-else class="space-y-6">
      <!-- Delivery Info Card -->
      <div class="card">
        <div class="flex justify-between items-start mb-4">
          <div>
            <h2 class="text-2xl font-bold mb-2">{{ trackingData.delivery.tracking_number }}</h2>
            <p class="text-gray-600">To: {{ trackingData.delivery.recipient_name }}</p>
          </div>
          <div>
            <span :class="getStatusClass(trackingData.delivery.status)" class="px-4 py-2 rounded-full font-semibold">
              {{ $t(`tracking.${trackingData.delivery.status}`) }}
            </span>
          </div>
        </div>

        <!-- Progress Bar -->
        <div class="mb-6">
          <div class="flex justify-between text-sm text-gray-600 mb-2">
            <span>{{ $t('tracking.progress') }}</span>
            <span>{{ trackingData.progress_percentage.toFixed(0) }}%</span>
          </div>
          <div class="w-full bg-gray-200 rounded-full h-3">
            <div :style="{ width: trackingData.progress_percentage + '%' }" class="bg-primary-600 h-3 rounded-full transition-all duration-500"></div>
          </div>
        </div>

        <!-- Delivery Details -->
        <div class="grid grid-cols-2 gap-4 text-sm">
          <div>
            <span class="text-gray-600">Cost:</span>
            <span class="font-semibold ml-2">{{ trackingData.delivery.total_cost }} {{ trackingData.delivery.currency }}</span>
          </div>
          <div>
            <span class="text-gray-600">{{ $t('tracking.estimatedDelivery') }}:</span>
            <span class="font-semibold ml-2">{{ formatDate(trackingData.delivery.estimated_delivery_date) }}</span>
          </div>
        </div>
      </div>

      <!-- Route Legs Timeline -->
      <div class="card">
        <h3 class="text-xl font-semibold mb-6">{{ $t('tracking.deliveryLegs') }}</h3>

        <div class="relative">
          <div class="absolute left-4 top-0 bottom-0 w-0.5 bg-gray-300"></div>
          
          <div v-for="(legStatus, index) in trackingData.leg_statuses" :key="legStatus.id" class="relative pl-12 pb-8 last:pb-0">
            <!-- Timeline Dot -->
            <div :class="['absolute left-0 w-8 h-8 rounded-full flex items-center justify-center border-4 border-white', getLegStatusColor(legStatus.status)]">
              <span class="text-white text-xs font-bold">{{ index + 1 }}</span>
            </div>

            <!-- Leg Content -->
            <div class="bg-gray-50 rounded-lg p-4">
              <div class="flex justify-between items-start mb-2">
                <div>
                  <h4 class="font-semibold">{{ $t('tracking.legNumber') }} {{ index + 1 }}</h4>
                  <p class="text-sm text-gray-600" v-if="legStatus.leg">
                    {{ legStatus.leg.origin_address }} → {{ legStatus.leg.destination_address }}
                  </p>
                </div>
                <span :class="['px-2 py-1 text-xs rounded-full font-semibold', getLegStatusBadge(legStatus.status)]">
                  {{ $t(`tracking.${legStatus.status}`) }}
                </span>
              </div>

              <div v-if="legStatus.leg" class="text-sm text-gray-600 mb-2">
                <span class="font-medium">{{ $t('tracking.carrier') }}:</span>
                {{ legStatus.leg.carrier?.name || 'N/A' }}
                <span class="mx-2">•</span>
                <span>{{ legStatus.leg.transport_type }}</span>
              </div>

              <div v-if="legStatus.current_location" class="text-sm">
                <span class="font-medium">{{ $t('tracking.currentLocation') }}:</span>
                <span class="text-gray-700 ml-1">{{ legStatus.current_location }}</span>
              </div>

              <div v-if="legStatus.notes" class="text-sm text-gray-600 mt-2 italic">
                {{ legStatus.notes }}
              </div>

              <div class="text-xs text-gray-500 mt-2">
                {{ formatDate(legStatus.timestamp) }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Actions -->
      <div class="flex justify-center">
        <button @click="resetTracking" class="btn-secondary">
          Track Another Delivery
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../services/api'

const route = useRoute()

const trackingNumber = ref('')
const trackingData = ref(null)
const loading = ref(false)

const trackDelivery = async () => {
  if (!trackingNumber.value) {
    alert('Please enter a tracking number')
    return
  }

  try {
    loading.value = true
    // In real implementation, we'd search by tracking number
    // For now, using delivery ID (would need backend endpoint to search by tracking number)
    const deliveriesResponse = await api.listDeliveries()
    const delivery = deliveriesResponse.data.find(d => d.tracking_number === trackingNumber.value)
    
    if (!delivery) {
      alert('Delivery not found')
      return
    }

    const response = await api.trackDelivery(delivery.id)
    trackingData.value = response.data
  } catch (error) {
    console.error('Error tracking delivery:', error)
    alert('Failed to track delivery. Please try again.')
  } finally {
    loading.value = false
  }
}

const resetTracking = () => {
  trackingData.value = null
  trackingNumber.value = ''
}

const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  const date = new Date(dateString)
  return date.toLocaleString()
}

const getStatusClass = (status) => {
  const classes = {
    'pending': 'bg-yellow-100 text-yellow-800',
    'confirmed': 'bg-blue-100 text-blue-800',
    'in_transit': 'bg-purple-100 text-purple-800',
    'delivered': 'bg-green-100 text-green-800',
    'failed': 'bg-red-100 text-red-800'
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

const getLegStatusColor = (status) => {
  const colors = {
    'pending': 'bg-gray-400',
    'in_progress': 'bg-blue-500',
    'completed': 'bg-green-500',
    'failed': 'bg-red-500'
  }
  return colors[status] || 'bg-gray-400'
}

const getLegStatusBadge = (status) => {
  const badges = {
    'pending': 'bg-gray-200 text-gray-700',
    'in_progress': 'bg-blue-100 text-blue-700',
    'completed': 'bg-green-100 text-green-700',
    'failed': 'bg-red-100 text-red-700'
  }
  return badges[status] || 'bg-gray-200 text-gray-700'
}

onMounted(() => {
  // Check if tracking number is in URL
  if (route.params.trackingNumber) {
    trackingNumber.value = route.params.trackingNumber
    trackDelivery()
  }
})
</script>
