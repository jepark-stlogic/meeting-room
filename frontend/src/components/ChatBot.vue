<script setup>
import { ref, nextTick, watch } from 'vue'
import api from '../api'

const isOpen = ref(false)
const message = ref('')
const messages = ref([
  { role: 'assistant', content: '안녕하세요! 회의실 예약 도우미입니다. 🤖\n\n무엇을 도와드릴까요?\n\n• "회의실 목록" - 사용 가능한 회의실 보기\n• "내일 오후 2시에 5명 회의할 수 있는 곳 있어?"\n• "회의실 A 예약해줘"' }
])
const loading = ref(false)
const chatContainer = ref(null)

function toggleChat() {
  isOpen.value = !isOpen.value
}

async function sendMessage() {
  if (!message.value.trim() || loading.value) return
  
  const userMessage = message.value.trim()
  messages.value.push({ role: 'user', content: userMessage })
  message.value = ''
  loading.value = true
  
  await scrollToBottom()
  
  try {
    const response = await api.post('/api/chat', { message: userMessage })
    messages.value.push({ role: 'assistant', content: response.data.response })
  } catch (error) {
    messages.value.push({ 
      role: 'assistant', 
      content: '죄송합니다, 오류가 발생했습니다. 다시 시도해주세요.' 
    })
  } finally {
    loading.value = false
    await scrollToBottom()
  }
}

async function scrollToBottom() {
  await nextTick()
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

function formatMessage(content) {
  // Convert markdown-like formatting
  return content
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>')
}

function handleKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    sendMessage()
  }
}
</script>

<template>
  <div class="chatbot-container">
    <!-- Chat Toggle Button -->
    <button 
      class="chat-toggle-btn"
      @click="toggleChat"
      :class="{ 'is-open': isOpen }"
    >
      <span v-if="!isOpen">🤖</span>
      <span v-else>✕</span>
    </button>
    
    <!-- Chat Window -->
    <Transition name="chat">
      <div v-if="isOpen" class="chat-window">
        <div class="chat-header">
          <div class="chat-header-info">
            <span class="chat-icon">🤖</span>
            <div>
              <h3>회의실 예약 도우미</h3>
              <span class="chat-status">온라인</span>
            </div>
          </div>
        </div>
        
        <div class="chat-messages" ref="chatContainer">
          <div 
            v-for="(msg, index) in messages" 
            :key="index"
            class="message"
            :class="msg.role"
          >
            <div class="message-content" v-html="formatMessage(msg.content)"></div>
          </div>
          <div v-if="loading" class="message assistant">
            <div class="message-content typing">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        </div>
        
        <div class="chat-input">
          <input
            v-model="message"
            type="text"
            placeholder="메시지를 입력하세요..."
            @keydown="handleKeydown"
            :disabled="loading"
          />
          <button 
            @click="sendMessage" 
            :disabled="!message.trim() || loading"
            class="send-btn"
          >
            ➤
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.chatbot-container {
  position: fixed;
  bottom: 1.5rem;
  right: 1.5rem;
  z-index: 1000;
}

.chat-toggle-btn {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary));
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.75rem;
  box-shadow: var(--shadow-lg), var(--shadow-glow);
  transition: all 0.3s ease;
}

.chat-toggle-btn:hover {
  transform: scale(1.1);
}

.chat-toggle-btn.is-open {
  background: var(--bg-tertiary);
  font-size: 1.25rem;
}

.chat-window {
  position: absolute;
  bottom: 80px;
  right: 0;
  width: 380px;
  height: 500px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-lg);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-header {
  padding: 1rem 1.25rem;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
}

.chat-header-info {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.chat-icon {
  font-size: 2rem;
}

.chat-header h3 {
  font-size: 1rem;
  font-weight: 600;
  margin: 0;
}

.chat-status {
  font-size: 0.75rem;
  color: var(--success);
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.message {
  max-width: 85%;
  animation: messageIn 0.3s ease;
}

@keyframes messageIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message.user {
  align-self: flex-end;
}

.message.assistant {
  align-self: flex-start;
}

.message-content {
  padding: 0.75rem 1rem;
  border-radius: var(--border-radius-sm);
  font-size: 0.9rem;
  line-height: 1.5;
}

.message.user .message-content {
  background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary));
  color: white;
  border-bottom-right-radius: 4px;
}

.message.assistant .message-content {
  background: var(--bg-tertiary);
  color: var(--text-primary);
  border-bottom-left-radius: 4px;
}

.message-content :deep(strong) {
  font-weight: 600;
}

/* Typing indicator */
.typing {
  display: flex;
  gap: 4px;
  padding: 1rem !important;
}

.typing span {
  width: 8px;
  height: 8px;
  background: var(--text-muted);
  border-radius: 50%;
  animation: typing 1.4s infinite;
}

.typing span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
    opacity: 0.4;
  }
  30% {
    transform: translateY(-4px);
    opacity: 1;
  }
}

.chat-input {
  padding: 1rem;
  background: var(--bg-secondary);
  border-top: 1px solid var(--border-color);
  display: flex;
  gap: 0.5rem;
}

.chat-input input {
  flex: 1;
  padding: 0.75rem 1rem;
  font-size: 0.9rem;
}

.send-btn {
  width: 44px;
  height: 44px;
  border-radius: var(--border-radius-sm);
  background: var(--accent-primary);
  color: white;
  border: none;
  cursor: pointer;
  font-size: 1rem;
  transition: all 0.2s ease;
}

.send-btn:hover:not(:disabled) {
  background: var(--accent-secondary);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Transitions */
.chat-enter-active,
.chat-leave-active {
  transition: all 0.3s ease;
}

.chat-enter-from,
.chat-leave-to {
  opacity: 0;
  transform: translateY(20px) scale(0.95);
}

@media (max-width: 480px) {
  .chat-window {
    width: calc(100vw - 2rem);
    height: calc(100vh - 120px);
    right: -0.5rem;
  }
}
</style>

