<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useRoomsStore } from '../stores/rooms'
import { useReservationsStore } from '../stores/reservations'
import { useAuthStore } from '../stores/auth'
import NavBar from '../components/NavBar.vue'

const route = useRoute()
const router = useRouter()
const roomsStore = useRoomsStore()
const reservationsStore = useReservationsStore()
const authStore = useAuthStore()

const roomId = computed(() => parseInt(route.params.roomId))
const room = computed(() => roomsStore.rooms.find(r => r.id === roomId.value))

// Date selection
const selectedDate = ref(formatDateForInput(new Date()))

// Time slots (09:00 - 18:00, 30min intervals)
const timeSlots = computed(() => {
  const slots = []
  for (let hour = 9; hour < 18; hour++) {
    slots.push({ hour, minute: 0, label: `${String(hour).padStart(2, '0')}:00` })
    slots.push({ hour, minute: 30, label: `${String(hour).padStart(2, '0')}:30` })
  }
  return slots
})

// Selection state
const selectionStart = ref(null)
const selectionEnd = ref(null)
const isSelecting = ref(false)

const loading = ref(false)
const error = ref('')

onMounted(async () => {
  await roomsStore.fetchRooms()
  await loadReservations()
})

watch(selectedDate, loadReservations)

async function loadReservations() {
  if (roomId.value) {
    await reservationsStore.fetchReservations(roomId.value, selectedDate.value)
  }
}

function formatDateForInput(date) {
  return date.toISOString().split('T')[0]
}

function getSlotIndex(slot) {
  return (slot.hour - 9) * 2 + (slot.minute === 30 ? 1 : 0)
}

function getReservationForSlot(slot) {
  const slotStart = `${String(slot.hour).padStart(2, '0')}:${String(slot.minute).padStart(2, '0')}:00`
  const slotEnd = slot.minute === 30 
    ? `${String(slot.hour + 1).padStart(2, '0')}:00:00`
    : `${String(slot.hour).padStart(2, '0')}:30:00`
  
  return reservationsStore.reservations.find(r => {
    return r.start_time < slotEnd && r.end_time > slotStart
  })
}

function isSlotReserved(slot) {
  return !!getReservationForSlot(slot)
}

function isSlotSelected(slot) {
  if (selectionStart.value === null) return false
  
  const idx = getSlotIndex(slot)
  const startIdx = selectionStart.value
  const endIdx = selectionEnd.value ?? startIdx
  
  const minIdx = Math.min(startIdx, endIdx)
  const maxIdx = Math.max(startIdx, endIdx)
  
  return idx >= minIdx && idx <= maxIdx
}

function isSlotMine(slot) {
  const reservation = getReservationForSlot(slot)
  return reservation && reservation.user_id === authStore.user?.id
}

function handleSlotMouseDown(slot) {
  if (isSlotReserved(slot)) return
  
  const idx = getSlotIndex(slot)
  selectionStart.value = idx
  selectionEnd.value = idx
  isSelecting.value = true
}

function handleSlotMouseEnter(slot) {
  if (!isSelecting.value) return
  if (isSlotReserved(slot)) return
  
  const idx = getSlotIndex(slot)
  selectionEnd.value = idx
}

function handleSlotMouseUp() {
  isSelecting.value = false
}

function clearSelection() {
  selectionStart.value = null
  selectionEnd.value = null
  isSelecting.value = false
}

function getSelectedTimeRange() {
  if (selectionStart.value === null) return null
  
  const startIdx = Math.min(selectionStart.value, selectionEnd.value ?? selectionStart.value)
  const endIdx = Math.max(selectionStart.value, selectionEnd.value ?? selectionStart.value)
  
  const startSlot = timeSlots.value[startIdx]
  const endSlot = timeSlots.value[endIdx]
  
  const startTime = `${String(startSlot.hour).padStart(2, '0')}:${String(startSlot.minute).padStart(2, '0')}`
  const endTime = endSlot.minute === 30 
    ? `${String(endSlot.hour + 1).padStart(2, '0')}:00`
    : `${String(endSlot.hour).padStart(2, '0')}:30`
  
  return { startTime, endTime }
}

async function handleReserve() {
  const range = getSelectedTimeRange()
  if (!range) return
  
  error.value = ''
  loading.value = true
  
  try {
    await reservationsStore.createReservation({
      room_id: roomId.value,
      date: selectedDate.value,
      start_time: range.startTime,
      end_time: range.endTime
    })
    
    clearSelection()
    await loadReservations()
  } catch (e) {
    error.value = e.response?.data?.detail || '예약에 실패했습니다'
  } finally {
    loading.value = false
  }
}

function formatDisplayDate(dateStr) {
  const date = new Date(dateStr)
  return date.toLocaleDateString('ko-KR', { 
    year: 'numeric',
    month: 'long', 
    day: 'numeric',
    weekday: 'long'
  })
}

function changeDate(days) {
  const date = new Date(selectedDate.value)
  date.setDate(date.getDate() + days)
  selectedDate.value = formatDateForInput(date)
}
</script>

<template>
  <div class="reserve-page" @mouseup="handleSlotMouseUp">
    <NavBar />
    
    <main class="main-content container">
      <header class="page-header fade-in">
        <div class="header-top">
          <button class="btn-secondary btn-sm" @click="router.back()">← 뒤로</button>
        </div>
        <h1>
          <span class="room-icon">🚪</span>
          {{ room?.name || '회의실' }} 예약
        </h1>
        <div v-if="room" class="room-details-header">
          <span v-if="room.capacity" class="room-capacity">👥 수용 인원: {{ room.capacity }}명</span>
          <p v-if="room.description" class="room-description text-muted">{{ room.description }}</p>
        </div>
      </header>
      
      <!-- Date Selector -->
      <section class="date-section card fade-in" style="animation-delay: 0.1s">
        <div class="date-nav">
          <button class="btn-secondary btn-sm" @click="changeDate(-1)">← 이전</button>
          <div class="date-display">
            <input 
              type="date" 
              v-model="selectedDate"
              class="date-input"
            />
            <span class="date-text">{{ formatDisplayDate(selectedDate) }}</span>
          </div>
          <button class="btn-secondary btn-sm" @click="changeDate(1)">다음 →</button>
        </div>
      </section>
      
      <!-- Time Grid -->
      <section class="timegrid-section fade-in" style="animation-delay: 0.15s">
        <div class="timegrid-header">
          <h2>시간 선택</h2>
          <div class="legend">
            <span class="legend-item"><span class="dot available"></span> 예약 가능</span>
            <span class="legend-item"><span class="dot reserved"></span> 예약됨</span>
            <span class="legend-item"><span class="dot mine"></span> 내 예약</span>
            <span class="legend-item"><span class="dot selected"></span> 선택중</span>
          </div>
        </div>
        
        <div class="timegrid">
          <div 
            v-for="slot in timeSlots" 
            :key="slot.label"
            class="time-slot"
            :class="{
              'reserved': isSlotReserved(slot) && !isSlotMine(slot),
              'mine': isSlotMine(slot),
              'selected': isSlotSelected(slot),
              'selectable': !isSlotReserved(slot)
            }"
            @mousedown="handleSlotMouseDown(slot)"
            @mouseenter="handleSlotMouseEnter(slot)"
          >
            <span class="slot-time">{{ slot.label }}</span>
            <span v-if="isSlotReserved(slot)" class="slot-user">
              {{ getReservationForSlot(slot)?.username }}
            </span>
          </div>
        </div>
      </section>
      
      <!-- Selection Summary & Action -->
      <section v-if="selectionStart !== null" class="action-section card fade-in">
        <div class="selection-summary">
          <h3>선택한 시간</h3>
          <p class="selected-time">
            <span class="time-badge">{{ getSelectedTimeRange()?.startTime }}</span>
            <span class="time-separator">→</span>
            <span class="time-badge">{{ getSelectedTimeRange()?.endTime }}</span>
          </p>
        </div>
        
        <div v-if="error" class="error-message">{{ error }}</div>
        
        <div class="action-buttons">
          <button class="btn-secondary" @click="clearSelection">취소</button>
          <button class="btn-primary" @click="handleReserve" :disabled="loading">
            {{ loading ? '예약 중...' : '예약하기' }}
          </button>
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
.reserve-page {
  min-height: 100vh;
  user-select: none;
}

.main-content {
  padding: 2rem 1.5rem;
}

.page-header {
  margin-bottom: 2rem;
}

.header-top {
  margin-bottom: 1rem;
}

.page-header h1 {
  font-size: 1.75rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.room-icon {
  font-size: 1.5rem;
}

.room-details-header {
  margin-top: 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.room-details-header .room-capacity {
  font-size: 0.95rem;
  color: var(--accent-primary);
  font-weight: 500;
}

.room-details-header .room-description {
  font-size: 0.9rem;
  line-height: 1.5;
}

/* Date Section */
.date-section {
  margin-bottom: 2rem;
}

.date-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}

.date-display {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
}

.date-input {
  background: transparent;
  border: none;
  color: var(--accent-primary);
  font-family: var(--font-mono);
  text-align: center;
  cursor: pointer;
  width: auto;
}

.date-input::-webkit-calendar-picker-indicator {
  filter: invert(1);
  cursor: pointer;
}

.date-text {
  font-weight: 500;
  color: var(--text-primary);
}

/* Time Grid */
.timegrid-section {
  margin-bottom: 2rem;
}

.timegrid-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.timegrid-header h2 {
  font-size: 1.25rem;
  font-weight: 600;
}

.legend {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.8rem;
  color: var(--text-secondary);
}

.dot {
  width: 12px;
  height: 12px;
  border-radius: 4px;
}

.dot.available {
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
}

.dot.reserved {
  background: var(--danger);
  opacity: 0.7;
}

.dot.mine {
  background: var(--success);
}

.dot.selected {
  background: var(--accent-primary);
}

.timegrid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 0.5rem;
}

.time-slot {
  padding: 1rem 0.75rem;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-sm);
  text-align: center;
  transition: all 0.15s ease;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.time-slot.selectable {
  cursor: pointer;
}

.time-slot.selectable:hover {
  background: var(--bg-hover);
  border-color: var(--accent-primary);
}

.time-slot.reserved {
  background: rgba(239, 68, 68, 0.15);
  border-color: rgba(239, 68, 68, 0.3);
  cursor: not-allowed;
}

.time-slot.mine {
  background: rgba(16, 185, 129, 0.15);
  border-color: rgba(16, 185, 129, 0.3);
}

.time-slot.selected {
  background: rgba(99, 102, 241, 0.2);
  border-color: var(--accent-primary);
  box-shadow: 0 0 0 2px var(--accent-glow);
}

.slot-time {
  font-family: var(--font-mono);
  font-weight: 500;
  font-size: 0.95rem;
}

.slot-user {
  font-size: 0.75rem;
  color: var(--text-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.time-slot.reserved .slot-user {
  color: var(--danger);
}

.time-slot.mine .slot-user {
  color: var(--success);
}

/* Action Section */
.action-section {
  position: sticky;
  bottom: 1rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  box-shadow: var(--shadow-lg);
}

.selection-summary h3 {
  font-size: 0.9rem;
  color: var(--text-secondary);
  margin-bottom: 0.5rem;
}

.selected-time {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.time-badge {
  font-family: var(--font-mono);
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--accent-primary);
}

.time-separator {
  color: var(--text-muted);
}

.error-message {
  color: var(--danger);
  font-size: 0.9rem;
  padding: 0.75rem;
  background: rgba(239, 68, 68, 0.1);
  border-radius: var(--border-radius-sm);
  border: 1px solid rgba(239, 68, 68, 0.2);
}

.action-buttons {
  display: flex;
  gap: 1rem;
}

.action-buttons button {
  flex: 1;
}

@media (max-width: 640px) {
  .date-nav {
    flex-direction: column;
  }
  
  .timegrid {
    grid-template-columns: repeat(3, 1fr);
  }
  
  .legend {
    justify-content: center;
  }
}
</style>

