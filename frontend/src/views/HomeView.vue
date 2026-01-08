<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useRoomsStore } from '../stores/rooms'
import { useReservationsStore } from '../stores/reservations'
import NavBar from '../components/NavBar.vue'

const router = useRouter()
const authStore = useAuthStore()
const roomsStore = useRoomsStore()
const reservationsStore = useReservationsStore()

onMounted(async () => {
  await roomsStore.fetchRooms()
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

function goToReserve(roomId) {
  router.push(`/reserve/${roomId}`)
}
</script>

<template>
  <div class="home-page">
    <NavBar />
    
    <main class="main-content container">
      <header class="page-header fade-in">
        <h1>안녕하세요, {{ authStore.user?.username }}님! 👋</h1>
        <p class="text-muted">회의실을 선택하여 예약을 시작하세요</p>
      </header>
      
      <!-- Quick Stats -->
      <section class="stats-section fade-in" style="animation-delay: 0.1s">
        <div class="stat-card">
          <span class="stat-icon">🏢</span>
          <div class="stat-info">
            <span class="stat-value">{{ roomsStore.rooms.length }}</span>
            <span class="stat-label">등록된 회의실</span>
          </div>
        </div>
        <div class="stat-card">
          <span class="stat-icon">📋</span>
          <div class="stat-info">
            <span class="stat-value">{{ reservationsStore.myReservations.length }}</span>
            <span class="stat-label">나의 예약</span>
          </div>
        </div>
      </section>
      
      <!-- Rooms Grid -->
      <section class="rooms-section">
        <div class="section-header">
          <h2>회의실 목록</h2>
          <router-link to="/rooms" class="link-btn">관리 →</router-link>
        </div>
        
        <div v-if="roomsStore.rooms.length === 0" class="empty-state fade-in">
          <span class="empty-icon">🏠</span>
          <h3>등록된 회의실이 없습니다</h3>
          <p class="text-muted">회의실 관리에서 새 회의실을 등록하세요</p>
          <router-link to="/rooms" class="btn-primary">회의실 등록하기</router-link>
        </div>
        
        <div v-else class="rooms-grid">
          <div 
            v-for="(room, index) in roomsStore.rooms" 
            :key="room.id" 
            class="room-card fade-in"
            :style="{ animationDelay: `${0.15 + index * 0.05}s` }"
            @click="goToReserve(room.id)"
          >
            <div class="room-icon">🚪</div>
            <div class="room-info">
              <h3>{{ room.name }}</h3>
              <div class="room-meta">
                <span v-if="room.capacity" class="room-capacity">👥 {{ room.capacity }}명</span>
                <span v-else class="text-muted">클릭하여 예약</span>
              </div>
              <p v-if="room.description" class="room-desc text-muted">{{ room.description }}</p>
            </div>
            <div class="room-arrow">→</div>
          </div>
        </div>
      </section>
      
      <!-- My Reservations -->
      <section class="reservations-section">
        <div class="section-header">
          <h2>나의 예약</h2>
          <router-link to="/my-reservations" class="link-btn">전체보기 →</router-link>
        </div>
        
        <div v-if="reservationsStore.myReservations.length === 0" class="empty-state-small fade-in">
          <p class="text-muted">예약 내역이 없습니다</p>
        </div>
        
        <div v-else class="reservations-list">
          <div 
            v-for="(res, index) in reservationsStore.myReservations.slice(0, 3)" 
            :key="res.id" 
            class="reservation-item fade-in"
            :style="{ animationDelay: `${0.2 + index * 0.05}s` }"
          >
            <div class="res-date">
              <span class="res-day">{{ formatDate(res.date) }}</span>
              <span class="res-time">{{ formatTime(res.start_time) }} - {{ formatTime(res.end_time) }}</span>
            </div>
            <div class="res-room">{{ res.room_name }}</div>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
.home-page {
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

/* Stats */
.stats-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 2.5rem;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.25rem 1.5rem;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius);
}

.stat-icon {
  font-size: 2rem;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 600;
  font-family: var(--font-mono);
}

.stat-label {
  font-size: 0.85rem;
  color: var(--text-secondary);
}

/* Section Headers */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.section-header h2 {
  font-size: 1.25rem;
  font-weight: 600;
}

.link-btn {
  color: var(--accent-primary);
  text-decoration: none;
  font-size: 0.9rem;
  font-weight: 500;
}

.link-btn:hover {
  text-decoration: underline;
}

/* Rooms Grid */
.rooms-section {
  margin-bottom: 2.5rem;
}

.rooms-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1rem;
}

.room-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.25rem 1.5rem;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius);
  cursor: pointer;
  transition: all 0.2s ease;
}

.room-card:hover {
  background: var(--bg-hover);
  border-color: var(--accent-primary);
  transform: translateY(-2px);
  box-shadow: var(--shadow-glow);
}

.room-icon {
  font-size: 1.75rem;
}

.room-info {
  flex: 1;
}

.room-info h3 {
  font-size: 1.1rem;
  font-weight: 500;
  margin-bottom: 0.25rem;
}

.room-meta {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.room-capacity {
  font-size: 0.85rem;
  color: var(--accent-primary);
  font-weight: 500;
}

.room-info p,
.room-desc {
  font-size: 0.85rem;
  margin-top: 0.25rem;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 200px;
}

.room-arrow {
  font-size: 1.25rem;
  color: var(--text-muted);
  transition: transform 0.2s ease;
}

.room-card:hover .room-arrow {
  transform: translateX(4px);
  color: var(--accent-primary);
}

/* Empty States */
.empty-state {
  text-align: center;
  padding: 3rem 2rem;
  background: var(--bg-card);
  border: 1px dashed var(--border-color);
  border-radius: var(--border-radius);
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

.empty-state-small {
  padding: 2rem;
  text-align: center;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius);
}

/* Reservations */
.reservations-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.reservation-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 1.25rem;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-sm);
}

.res-date {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.res-day {
  font-weight: 500;
}

.res-time {
  font-size: 0.85rem;
  color: var(--text-secondary);
  font-family: var(--font-mono);
}

.res-room {
  padding: 0.35rem 0.75rem;
  background: var(--bg-tertiary);
  border-radius: 9999px;
  font-size: 0.85rem;
  color: var(--accent-secondary);
}
</style>

