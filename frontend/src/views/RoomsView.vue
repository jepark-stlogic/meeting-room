<script setup>
import { ref, onMounted } from 'vue'
import { useRoomsStore } from '../stores/rooms'
import NavBar from '../components/NavBar.vue'

const roomsStore = useRoomsStore()

const newRoomName = ref('')
const newRoomDescription = ref('')
const newRoomCapacity = ref(null)
const error = ref('')
const loading = ref(false)

onMounted(async () => {
  await roomsStore.fetchRooms()
})

async function handleCreateRoom() {
  if (!newRoomName.value.trim()) {
    error.value = '회의실 이름을 입력해주세요'
    return
  }
  
  error.value = ''
  loading.value = true
  
  try {
    await roomsStore.createRoom({
      name: newRoomName.value.trim(),
      description: newRoomDescription.value.trim() || null,
      capacity: newRoomCapacity.value || null
    })
    newRoomName.value = ''
    newRoomDescription.value = ''
    newRoomCapacity.value = null
  } catch (e) {
    error.value = e.response?.data?.detail || '회의실 등록에 실패했습니다'
  } finally {
    loading.value = false
  }
}

async function handleDeleteRoom(roomId, roomName) {
  if (!confirm(`"${roomName}" 회의실을 삭제하시겠습니까?`)) {
    return
  }
  
  try {
    await roomsStore.deleteRoom(roomId)
  } catch (e) {
    alert(e.response?.data?.detail || '회의실 삭제에 실패했습니다')
  }
}

function formatDate(dateStr) {
  const date = new Date(dateStr)
  return date.toLocaleDateString('ko-KR', { 
    year: 'numeric',
    month: 'short', 
    day: 'numeric'
  })
}
</script>

<template>
  <div class="rooms-page">
    <NavBar />
    
    <main class="main-content container">
      <header class="page-header fade-in">
        <h1>회의실 관리</h1>
        <p class="text-muted">회의실을 등록하고 관리하세요</p>
      </header>
      
      <!-- Add Room Form -->
      <section class="add-room-section card fade-in" style="animation-delay: 0.1s">
        <h2>새 회의실 등록</h2>
        <form @submit.prevent="handleCreateRoom" class="add-room-form">
          <div class="form-row">
            <div class="form-group">
              <label for="roomName">회의실 이름 *</label>
              <input
                id="roomName"
                v-model="newRoomName"
                type="text"
                placeholder="예: 회의실 A"
                :disabled="loading"
              />
            </div>
            <div class="form-group capacity-group">
              <label for="roomCapacity">수용 인원</label>
              <input
                id="roomCapacity"
                v-model.number="newRoomCapacity"
                type="number"
                min="1"
                placeholder="예: 10"
                :disabled="loading"
              />
            </div>
          </div>
          <div class="form-group">
            <label for="roomDescription">설명</label>
            <textarea
              id="roomDescription"
              v-model="newRoomDescription"
              placeholder="회의실에 대한 간략한 설명을 입력하세요 (선택사항)"
              rows="2"
              :disabled="loading"
            ></textarea>
          </div>
          <div v-if="error" class="error-message">{{ error }}</div>
          <button type="submit" class="btn-primary" :disabled="loading">
            {{ loading ? '등록 중...' : '회의실 등록' }}
          </button>
        </form>
      </section>
      
      <!-- Rooms List -->
      <section class="rooms-list-section">
        <h2>등록된 회의실 ({{ roomsStore.rooms.length }})</h2>
        
        <div v-if="roomsStore.rooms.length === 0" class="empty-state fade-in">
          <span class="empty-icon">🏠</span>
          <h3>등록된 회의실이 없습니다</h3>
          <p class="text-muted">위의 폼에서 새 회의실을 등록하세요</p>
        </div>
        
        <div v-else class="rooms-list">
          <div 
            v-for="(room, index) in roomsStore.rooms" 
            :key="room.id" 
            class="room-item fade-in"
            :style="{ animationDelay: `${0.15 + index * 0.05}s` }"
          >
            <div class="room-info">
              <div class="room-icon">🚪</div>
              <div class="room-details">
                <h3>{{ room.name }}</h3>
                <div class="room-meta">
                  <span v-if="room.capacity" class="room-capacity">👥 {{ room.capacity }}명</span>
                  <span class="room-date text-muted">등록일: {{ formatDate(room.created_at) }}</span>
                </div>
                <p v-if="room.description" class="room-description text-muted">{{ room.description }}</p>
              </div>
            </div>
            <div class="room-actions">
              <router-link :to="`/reserve/${room.id}`" class="btn-secondary btn-sm">
                예약하기
              </router-link>
              <button 
                class="btn-danger btn-sm" 
                @click="handleDeleteRoom(room.id, room.name)"
              >
                삭제
              </button>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
.rooms-page {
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

/* Add Room Section */
.add-room-section {
  margin-bottom: 2.5rem;
}

.add-room-section h2 {
  font-size: 1.1rem;
  font-weight: 500;
  margin-bottom: 1rem;
}

.add-room-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.form-row {
  display: flex;
  gap: 1rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  flex: 1;
}

.form-group label {
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--text-secondary);
}

.capacity-group {
  max-width: 150px;
}

textarea {
  font-family: var(--font-sans);
  font-size: 1rem;
  padding: 0.75rem 1rem;
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-sm);
  color: var(--text-primary);
  width: 100%;
  resize: vertical;
  min-height: 60px;
}

textarea:focus {
  outline: none;
  border-color: var(--accent-primary);
  box-shadow: 0 0 0 3px var(--accent-glow);
}

textarea::placeholder {
  color: var(--text-muted);
}

.error-message {
  color: var(--danger);
  font-size: 0.9rem;
}

/* Rooms List */
.rooms-list-section h2 {
  font-size: 1.25rem;
  font-weight: 600;
  margin-bottom: 1rem;
}

.rooms-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.room-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.25rem 1.5rem;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius);
  transition: all 0.2s ease;
}

.room-item:hover {
  background: var(--bg-hover);
}

.room-info {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.room-icon {
  font-size: 1.75rem;
}

.room-details h3 {
  font-size: 1.1rem;
  font-weight: 500;
  margin-bottom: 0.25rem;
}

.room-meta {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 0.25rem;
}

.room-capacity {
  font-size: 0.85rem;
  color: var(--accent-primary);
  font-weight: 500;
}

.room-date {
  font-size: 0.85rem;
}

.room-description {
  font-size: 0.85rem;
  margin-top: 0.25rem;
  line-height: 1.4;
}

.room-actions {
  display: flex;
  gap: 0.5rem;
}

/* Empty State */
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

@media (max-width: 640px) {
  .form-row {
    flex-direction: column;
  }
  
  .capacity-group {
    max-width: none;
  }
  
  .room-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }
  
  .room-actions {
    width: 100%;
  }
  
  .room-actions button,
  .room-actions a {
    flex: 1;
  }
}
</style>

