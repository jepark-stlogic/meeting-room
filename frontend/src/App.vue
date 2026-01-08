<script setup>
import { RouterView } from 'vue-router'
import { useAuthStore } from './stores/auth'
import { useThemeStore } from './stores/theme'
import { onMounted, computed } from 'vue'
import ChatBot from './components/ChatBot.vue'

const authStore = useAuthStore()
const themeStore = useThemeStore() // Initialize theme on app load

const showChatBot = computed(() => authStore.isAuthenticated)

onMounted(() => {
  authStore.checkAuth()
})
</script>

<template>
  <div class="app bg-grid">
    <RouterView />
    <ChatBot v-if="showChatBot" />
  </div>
</template>

<style scoped>
.app {
  min-height: 100vh;
}
</style>

