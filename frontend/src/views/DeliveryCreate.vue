<template>
  <div class="delivery-create">
    <h1 class="text-3xl font-bold mb-8">{{ $t('createDelivery.title') }}</h1>

    <!-- Progress Steps -->
    <div class="flex justify-between mb-8">
      <div v-for="(stepName, index) in steps" :key="index" class="flex items-center">
        <div :class="['w-10 h-10 rounded-full flex items-center justify-center font-semibold', currentStep > index ? 'bg-primary-600 text-white' : currentStep === index ? 'bg-primary-600 text-white' : 'bg-gray-300 text-gray-600']">
          {{ index + 1 }}
        </div>
        <div v-if="index < steps.length - 1" class="w-24 h-1 bg-gray-300 mx-2"></div>
      </div>
    </div>

    <!-- Step 1: Package Details & Route Search -->
    <div v-if="currentStep === 0" class="card">
      <h2 class="text-2xl font-semibold mb-6">{{ $t('createDelivery.packageDetails') }}</h2>
      
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        <div>
          <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.weight') }} *</label>
          <input v-model.number="packageData.weight_kg" type="number" step="0.1" class="input-field" required />
        </div>
        <div>
          <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.category') }}</label>
          <select v-model="packageData.category" class="input-field">
            <option value="electronics">Electronics</option>
            <option value="documents">Documents</option>
            <option value="food">Food</option>
            <option value="clothing">Clothing</option>
            <option value="other">Other</option>
          </select>
        </div>
      </div>

      <div class="grid grid-cols-3 gap-4 mb-6">
        <div>
          <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.length') }}</label>
          <input v-model.number="packageData.length_cm" type="number" class="input-field" />
        </div>
        <div>
          <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.width') }}</label>
          <input v-model.number="packageData.width_cm" type="number" class="input-field" />
        </div>
        <div>
          <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.height') }}</label>
          <input v-model.number="packageData.height_cm" type="number" class="input-field" />
        </div>
      </div>

      <div class="mb-4">
        <label class="flex items-center">
          <input v-model="packageData.fragile" type="checkbox" class="mr-2" />
          <span class="text-sm font-medium">{{ $t('createDelivery.fragile') }}</span>
        </label>
      </div>

      <hr class="my-6" />

      <h3 class="text-xl font-semibold mb-4">Route Information</h3>
      
      <div class="mb-4">
        <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.origin') }} *</label>
        <input v-model="routeSearch.origin" type="text" class="input-field" placeholder="Lagos, Nigeria" required />
      </div>

      <div class="mb-6">
        <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.destination') }} *</label>
        <input v-model="routeSearch.destination" type="text" class="input-field" placeholder="Accra, Ghana" required />
      </div>

      <button @click="findRoutes" :disabled="loading" class="btn-primary w-full">
        {{ loading ? $t('common.loading') : $t('createDelivery.findRoutes') }}
      </button>
    </div>

    <!-- Step 2: Route Selection -->
    <div v-if="currentStep === 1" class="card">
      <h2 class="text-2xl font-semibold mb-6">{{ $t('createDelivery.routeOptions') }}</h2>

      <div v-if="routeOptions.length === 0" class="text-center py-8 text-gray-500">
        No routes available. Please update your search.
      </div>

      <div v-else class="space-y-4">
        <div v-for="route in routeOptions" :key="route.id" 
             @click="selectRoute(route)"
             :class="['border-2 rounded-lg p-4 cursor-pointer transition', selectedRoute?.id === route.id ? 'border-primary-600 bg-primary-50' : 'border-gray-200 hover:border-primary-300']">
          
          <div class="flex justify-between items-start mb-4">
            <div>
              <span class="text-lg font-semibold text-primary-600">{{ route.route_type?.toUpperCase() }}</span>
              <div class="text-sm text-gray-600 mt-1">{{ route.legs?.length }} {{ route.legs?.length === 1 ? 'leg' : 'legs' }}</div>
            </div>
            <div class="text-right">
              <div class="text-2xl font-bold">{{ route.estimated_cost }} {{ route.currency }}</div>
              <div class="text-sm text-gray-600">{{ route.estimated_duration_hours?.toFixed(1) }} {{ $t('createDelivery.hours') }}</div>
            </div>
          </div>

          <!-- Route Legs -->
          <div class="space-y-2">
            <div v-for="(leg, idx) in route.legs" :key="idx" class="flex items-center text-sm">
              <div class="w-6 h-6 rounded-full bg-gray-200 flex items-center justify-center mr-3 flex-shrink-0">
                {{ idx + 1 }}
              </div>
              <div class="flex-1">
                <div class="font-medium">{{ leg.origin_address }} → {{ leg.destination_address }}</div>
                <div class="text-gray-600 text-xs">{{ leg.transport_type }} • {{ leg.distance_km?.toFixed(0) }} km</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="flex gap-4 mt-6">
        <button @click="currentStep = 0" class="btn-secondary flex-1">{{ $t('common.back') }}</button>
        <button @click="currentStep = 2" :disabled="!selectedRoute" class="btn-primary flex-1">{{ $t('common.next') }}</button>
      </div>
    </div>

    <!-- Step 3: Recipient Details -->
    <div v-if="currentStep === 2" class="card">
      <h2 class="text-2xl font-semibold mb-6">{{ $t('createDelivery.recipientInfo') }}</h2>

      <div class="mb-4">
        <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.recipientName') }} *</label>
        <input v-model="deliveryData.recipient_name" type="text" class="input-field" required />
      </div>

      <div class="mb-4">
        <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.recipientPhone') }} *</label>
        <input v-model="deliveryData.recipient_phone" type="tel" class="input-field" required />
      </div>

      <div class="mb-6">
        <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.recipientAddress') }} *</label>
        <textarea v-model="deliveryData.recipient_address" rows="2" class="input-field"></textarea>
      </div>

      <hr class="my-6" />

      <h3 class="text-lg font-semibold mb-4">{{ $t('createDelivery.senderInfo') }}</h3>

      <div class="mb-4">
        <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.senderName') }}</label>
        <input v-model="deliveryData.sender_name" type="text" class="input-field" />
      </div>

      <div class="mb-4">
        <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.senderPhone') }}</label>
        <input v-model="deliveryData.sender_phone" type="tel" class="input-field" />
      </div>

      <div class="mb-6">
        <label class="block text-sm font-medium mb-2">{{ $t('createDelivery.notes') }}</label>
        <textarea v-model="deliveryData.notes" rows="3" class="input-field"></textarea>
      </div>

      <div class="bg-gray-100 p-4 rounded-lg mb-6">
        <div class="flex justify-between mb-2">
          <span class="font-semibold">{{ $t('createDelivery.totalCost') }}:</span>
          <span class="text-2xl font-bold text-primary-600">{{ selectedRoute?.estimated_cost }} {{ selectedRoute?.currency }}</span>
        </div>
        <div class="flex justify-between text-sm text-gray-600">
          <span>{{ $t('createDelivery.estimatedDelivery') }}:</span>
          <span>{{ selectedRoute?.estimated_duration_hours?.toFixed(1) }} {{ $t('createDelivery.hours') }}</span>
        </div>
      </div>

      <div class="flex gap-4">
        <button @click="currentStep = 1" class="btn-secondary flex-1">{{ $t('common.back') }}</button>
        <button @click="createDelivery" :disabled="creating" class="btn-primary flex-1">
          {{ creating ? $t('common.loading') : $t('createDelivery.createDelivery') }}
        </button>
      </div>
    </div>

    <!-- Success Modal -->
    <div v-if="showSuccess" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div class="bg-white rounded-lg p-8 max-w-md mx-4">
        <div class="text-center">
          <div class="text-6xl mb-4">✅</div>
          <h3 class="text-2xl font-bold mb-4">{{ $t('createDelivery.success') }}</h3>
          <p class="text-gray-600 mb-2">{{ $t('createDelivery.trackingNumber') }}:</p>
          <p class="text-2xl font-mono font-bold text-primary-600 mb-6">{{ createdTracking }}</p>
          <div class="flex gap-4">
            <router-link :to="`/track/${createdTracking}`" class="btn-primary flex-1">
              {{ $t('nav.track') }}
            </router-link>
            <router-link to="/" class="btn-secondary flex-1">{{ $t('nav.dashboard') }}</router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api'

const router = useRouter()

const currentStep = ref(0)
const steps = ['Package & Route', 'Select Route', 'Recipient Details']
const loading = ref(false)
const creating = ref(false)
const showSuccess = ref(false)
const createdTracking = ref('')

const packageData = ref({
  weight_kg: null,
  length_cm: null,
  width_cm: null,
  height_cm: null,
  category: 'other',
  fragile: false
})

const routeSearch = ref({
  origin: '',
  destination: ''
})

const routeOptions = ref([])
const selectedRoute = ref(null)

const deliveryData = ref({
  recipient_name: '',
  recipient_phone: '',
  recipient_address: '',
  sender_name: '',
  sender_phone: '',
  notes: ''
})

const findRoutes = async () => {
  if (!routeSearch.value.origin || !routeSearch.value.destination || !packageData.value.weight_kg) {
    alert('Please fill in all required fields')
    return
  }

  try {
    loading.value = true
    const response = await api.suggestRoutes({
      origin: routeSearch.value.origin,
      destination: routeSearch.value.destination,
      package: packageData.value,
      preference: 'balanced'
    })
    
    routeOptions.value = response.data.routes
    currentStep.value = 1
  } catch (error) {
    console.error('Error finding routes:', error)
    alert('Failed to find routes. Please try again.')
  } finally {
    loading.value = false
  }
}

const selectRoute = (route) => {
  selectedRoute.value = route
}

const createDelivery = async () => {
  if (!deliveryData.value.recipient_name || !deliveryData.value.recipient_phone || !deliveryData.value.recipient_address) {
    alert('Please fill in all required recipient fields')
    return
  }

  try {
    creating.value = true
    const response = await api.createDelivery({
      route_id: selectedRoute.value.id,
      package: packageData.value,
      ...deliveryData.value
    })
    
    createdTracking.value = response.data.tracking_number
    showSuccess.value = true
  } catch (error) {
    console.error('Error creating delivery:', error)
    alert('Failed to create delivery. Please try again.')
  } finally {
    creating.value = false
  }
}
</script>
