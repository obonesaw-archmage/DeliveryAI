<template>
  <div id="app" class="min-h-screen bg-gray-50">
    <!-- Navigation -->
    <nav class="bg-white shadow-lg">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between h-16">
          <div class="flex items-center">
            <router-link to="/" class="flex items-center">
              <span class="text-2xl font-bold text-primary-600">Delivery</span>
              <span class="text-2xl font-bold text-gray-800">AI</span>
            </router-link>
            <div class="hidden md:ml-10 md:flex md:space-x-8">
              <router-link to="/" class="nav-link">{{ $t('nav.dashboard') }}</router-link>
              <router-link to="/create" class="nav-link">{{ $t('nav.createDelivery') }}</router-link>
              <router-link to="/track" class="nav-link">{{ $t('nav.track') }}</router-link>
            </div>
          </div>
          <div class="flex items-center space-x-4">
            <!-- Language Switcher -->
            <button @click="toggleLanguage" class="btn-secondary text-sm">
              {{ currentLocale === 'en' ? '🇫🇷 FR' : '🇬🇧 EN' }}
            </button>
          </div>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <main class="max-w-7xl mx-auto py-8 px-4 sm:px-6 lg:px-8">
      <router-view />
    </main>

    <!-- Footer -->
    <footer class="bg-gray-800 text-white mt-12">
      <div class="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
        <p class="text-center text-sm">
          &copy; 2026 DeliveryAI. {{ $t('footer.rights') }}
        </p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { computed } from 'vue'

const { locale } = useI18n()

const currentLocale = computed(() => locale.value)

const toggleLanguage = () => {
  locale.value = locale.value === 'en' ? 'fr' : 'en'
}
</script>

<style scoped>
.nav-link {
  @apply inline-flex items-center px-1 pt-1 border-b-2 border-transparent text-sm font-medium text-gray-500 hover:text-gray-700 hover:border-gray-300 transition duration-150;
}

.router-link-active {
  @apply text-primary-600 border-primary-600;
}
</style>
