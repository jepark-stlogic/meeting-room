import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../api'

export const useRoomsStore = defineStore('rooms', () => {
  const rooms = ref([])
  const loading = ref(false)

  async function fetchRooms() {
    loading.value = true
    try {
      const response = await api.get('/api/rooms')
      rooms.value = response.data
    } finally {
      loading.value = false
    }
  }

  async function createRoom(roomData) {
    const response = await api.post('/api/rooms', roomData)
    rooms.value.push(response.data)
    return response.data
  }

  async function deleteRoom(roomId) {
    await api.delete(`/api/rooms/${roomId}`)
    rooms.value = rooms.value.filter(r => r.id !== roomId)
  }

  return {
    rooms,
    loading,
    fetchRooms,
    createRoom,
    deleteRoom
  }
})

