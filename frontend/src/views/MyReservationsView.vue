<script setup>
import { onMounted } from 'vue'
import { useReservationsStore } from '../stores/reservations'
import NavBar from '../components/NavBar.vue'

const reservationsStore = useReservationsStore()

onMounted(async () => {
  await reservationsStore.fetchMyReservations()
})

function formatDate(dateStr) {
  const date = new Date(dateStr)
  return date.toLocaleDateString('ko-KR', { 
    year: 'numeric',
    month: 'long', 
    day: 'numeric',
    weekday: 'short'
  })
}

function formatTime(timeStr) {
  return timeStr.slice(0, 5)
}

function isUpcoming(dateStr) {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const resDate = new Date(dateStr)
  return resDate >= today
}

async function handleCancel(reservationId) {
  if (!confirm('이 예약을 취소하시겠습니까?')) {
    return
  }
  
  try {
    await reservationsStore.deleteReservation(reservationId)
  } catch (e) {
    alert(e.response?.data?.detail || '예약 취소에 실패했습니다')
  }
}
</script>

<template>
  <div class="my-reservations-page">
    <NavBar />
    
    <main class="main-content container">
      <header class="page-header fade-in">
        <h1>나의 예약</h1>
        <p class="text-muted">예약 현황을 확인하고 관리하세요</p>
      </header>
      
      <section class="reservations-section">
        <div v-if="reservationsStore.loading" class="loading-state">
          <p>불러오는 중...</p>
        </div>
        
        <div v-else-if="reservationsStore.myReservations.length === 0" class="empty-state fade-in">
          <span class="empty-icon">📋</span>
          <h3>예약 내역이 없습니다</h3>
          <p class="text-muted">회의실을 선택하여 예약을 시작하세요</p>
          <router-link to="/" class="btn-primary">회의실 보기</router-link>
        </div>
        
        <div v-else class="reservations-list">
          <div 
            v-for="(res, index) in reservationsStore.myReservations" 
            :key="res.id" 
            class="reservation-card fade-in"
            :class="{ 'past': !isUpcoming(res.date) }"
            :style="{ animationDelay: `${0.1 + index * 0.05}s` }"
          >
            <div class="res-status">
              <span v-if="isUpcoming(res.date)" class="status-badge upcoming">예정</span>
              <span v-else class="status-badge past">지난 예약</span>
            </div>
            
            <div class="res-main">
              <div class="res-room">
                <span class="room-icon">🚪</span>
                <span class="room-name">{{ res.room_name }}</span>
              </div>
              
              <div class="res-datetime">
                <div class="res-date">{{ formatDate(res.date) }}</div>
                <div class="res-time">
                  <span class="time-badge">{{ formatTime(res.start_time) }}</span>
                  <span class="time-sep">-</span>
                  <span class="time-badge">{{ formatTime(res.end_time) }}</span>
                </div>
              </div>
            </div>
            
            <div class="res-actions" v-if="isUpcoming(res.date)">
              <button class="btn-danger btn-sm" @click="handleCancel(res.id)">
                취소
              </button>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
.my-reservations-page {
  min-height: 100vh;
}

.main-content {
  padding: 2rem 1.5rem;
}

.page-header {
  margin-bottom: 2rem;
}

.page-header h1 {
  font-size: 1.75rem;
  font-weight: 600;
  margin-bottom: 0.5rem;
}

/* States */
.loading-state,
.empty-state {
  text-align: center;
  padding: 3rem 2rem;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius);
}

.empty-state {
  border-style: dashed;
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
  display: block;
}

.empty-state h3 {
  font-size: 1.1rem;
  margin-bottom: 0.5rem;
}

.empty-state p {
  margin-bottom: 1.5rem;
}

/* Reservations List */
.reservations-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.reservation-card {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 1.5rem;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius);
  transition: all 0.2s ease;
}

.reservation-card:hover {
  background: var(--bg-hover);
}

.reservation-card.past {
  opacity: 0.6;
}

.res-status {
  flex-shrink: 0;
}

.status-badge {
  padding: 0.35rem 0.75rem;
  border-radius: 9999px;
  font-size: 0.8rem;
  font-weight: 500;
}

.status-badge.upcoming {
  background: rgba(99, 102, 241, 0.15);
  color: var(--accent-secondary);
}

.status-badge.past {
  background: var(--bg-tertiary);
  color: var(--text-muted);
}

.res-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.res-room {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.room-icon {
  font-size: 1.25rem;
}

.room-name {
  font-size: 1.1rem;
  font-weight: 500;
}

.res-datetime {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.res-date {
  color: var(--text-secondary);
  font-size: 0.9rem;
}

.res-time {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.time-badge {
  font-family: var(--font-mono);
  font-size: 1rem;
  font-weight: 500;
  color: var(--accent-primary);
}

.time-sep {
  color: var(--text-muted);
}

.res-actions {
  flex-shrink: 0;
}

@media (max-width: 640px) {
  .reservation-card {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .res-actions {
    width: 100%;
  }
  
  .res-actions button {
    width: 100%;
  }
}
</style>

