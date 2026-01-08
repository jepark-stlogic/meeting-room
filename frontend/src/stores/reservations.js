import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../api'

export const useReservationsStore = defineStore('reservations', () => {
  const reservations = ref([])
  const myReservations = ref([])
  const loading = ref(false)

  async function fetchReservations(roomId, date) {
    loading.value = true
    try {
      const params = {}
      if (roomId) params.room_id = roomId
      if (date) params.date = date
      
      const response = await api.get('/api/reservations', { params })
      reservations.value = response.data
    } finally {
      loading.value = false
    }
  }

  async function fetchMyReservations() {
    loading.value = true
    try {
      const response = await api.get('/api/reservations/my')
      myReservations.value = response.data
    } finally {
      loading.value = false
    }
  }

  async function createReservation(data) {
    const response = await api.post('/api/reservations', data)
    reservations.value.push(response.data)
    return response.data
  }

  async function deleteReservation(reservationId) {
    await api.delete(`/api/reservations/${reservationId}`)
    reservations.value = reservations.value.filter(r => r.id !== reservationId)
    myReservations.value = myReservations.value.filter(r => r.id !== reservationId)
  }

  return {
    reservations,
    myReservations,
    loading,
    fetchReservations,
    fetchMyReservations,
    createReservation,
    deleteReservation
  }
})

