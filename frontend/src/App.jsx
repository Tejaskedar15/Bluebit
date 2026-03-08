import { useState, useRef, useEffect } from 'react'
import ChatMessage from './components/ChatMessage'
import QuickReplies from './components/QuickReplies'
import ChatInput from './components/ChatInput'

const API_BASE = '/api'

function getSessionId() {
  let id = sessionStorage.getItem('senate_bot_session')
  if (!id) {
    id = 'sess_' + Math.random().toString(36).slice(2) + Date.now().toString(36)
    sessionStorage.setItem('senate_bot_session', id)
  }
  return id
}

export default function App() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)
  const sessionId = getSessionId()

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const sendMessage = async (text, files = []) => {
    if ((!text?.trim() && files.length === 0) || loading) return

    // Create UI message representation
    let userMsgContent = text?.trim() || ''
    if (files.length > 0) {
      const fileNames = files.map(f => f.name).join(', ')
      userMsgContent += `\n[Attached: ${fileNames}]`
    }
    const userMsg = { role: 'user', content: userMsgContent }

    setMessages((m) => [...m, userMsg])
    setLoading(true)

    try {
      let uploadedFileIds = null

      // Step 1: Upload files to GridFS if present
      if (files.length > 0) {
        const formData = new FormData()
        files.forEach(f => formData.append('files', f))

        const uploadRes = await fetch(`${API_BASE}/upload`, {
          method: 'POST',
          body: formData,
        })

        if (!uploadRes.ok) {
          throw new Error('File upload failed')
        }

        const uploadData = await uploadRes.json()
        uploadedFileIds = uploadData.file_ids
      }

      // Step 2: Send Chat Message with file IDs
      const chatPayload = {
        session_id: sessionId,
        message: text?.trim() || 'Attached documents',
      }
      if (uploadedFileIds) {
        chatPayload.file_ids = uploadedFileIds
      }

      const res = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(chatPayload),
      })
      const data = await res.json()
      const botMsg = {
        role: 'assistant',
        content: data.message,
        quick_replies: data.quick_replies || [],
        form_slots: data.form_slots,
        application_id: data.application_id,
        status: data.status,
      }
      setMessages((m) => [...m, botMsg])
    } catch (err) {
      setMessages((m) => [
        ...m,
        {
          role: 'assistant',
          content: 'Sorry, the service is temporarily unavailable. Please try again.',
          quick_replies: [],
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleQuickReply = (payload) => {
    sendMessage(payload)
  }

  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-b from-senate-50/50 to-ink-50">
      <header className="flex-none border-b border-ink-200/80 bg-white/90 backdrop-blur shadow-sm">
        <div className="max-w-2xl mx-auto px-4 py-4 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-senate-600 flex items-center justify-center shadow-md">
            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
            </svg>
          </div>
          <div>
            <h1 className="font-display font-semibold text-lg text-ink-900">Senate Bot Administrator</h1>
            <p className="text-sm text-ink-500">Digital Governance ChatOps</p>
          </div>
        </div>
      </header>

      <main className="flex-1 flex flex-col max-w-2xl w-full mx-auto px-4 py-6">
        {messages.length === 0 && (
          <div className="flex-1 flex flex-col items-center justify-center text-center py-12">
            <p className="text-ink-600 mb-2">Say hello to get started</p>
            <button
              onClick={() => sendMessage('Hello')}
              className="px-6 py-3 rounded-xl bg-senate-600 text-white font-medium shadow-lg hover:bg-senate-700 transition"
            >
              Start conversation
            </button>
          </div>
        )}

        <div className="flex-1 overflow-y-auto space-y-4 min-h-0">
          {messages.map((msg, i) => (
            <div key={i}>
              <ChatMessage message={msg} />
              {msg.quick_replies && msg.quick_replies.length > 0 && (
                <QuickReplies replies={msg.quick_replies} onSelect={handleQuickReply} />
              )}
            </div>
          ))}
          {loading && (
            <div className="flex gap-2 items-center text-ink-500 text-sm">
              <span className="inline-flex gap-1">
                <span className="w-2 h-2 rounded-full bg-senate-500 animate-bounce" style={{ animationDelay: '0ms' }} />
                <span className="w-2 h-2 rounded-full bg-senate-500 animate-bounce" style={{ animationDelay: '150ms' }} />
                <span className="w-2 h-2 rounded-full bg-senate-500 animate-bounce" style={{ animationDelay: '300ms' }} />
              </span>
              <span>Thinking...</span>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {messages.length > 0 && (
          <ChatInput onSend={sendMessage} disabled={loading} />
        )}
      </main>
    </div>
  )
}
