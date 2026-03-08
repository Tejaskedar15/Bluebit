import { useState, useRef } from 'react'

export default function ChatInput({ onSend, disabled }) {
  const [value, setValue] = useState('')
  const [files, setFiles] = useState([])
  const fileInputRef = useRef(null)

  const handleSubmit = (e) => {
    e.preventDefault()
    if (value.trim() || files.length > 0) {
      onSend(value.trim(), files)
      setValue('')
      setFiles([])
    }
  }

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      const selectedFiles = Array.from(e.target.files)
      setFiles(selectedFiles)
      const fileNames = selectedFiles.map(f => f.name).join(', ')
      const newValue = value ? `${value}\n[Attached: ${fileNames}]` : `[Attached: ${fileNames}]`
      setValue(newValue)
      // reset file input
      e.target.value = null
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex-none pt-4">
      <div className="flex gap-2 rounded-2xl bg-white border border-ink-200 shadow-sm p-2 focus-within:ring-2 focus-within:ring-senate-500/30 focus-within:border-senate-400">
        <button
          type="button"
          disabled={disabled}
          onClick={() => fileInputRef.current?.click()}
          className="p-3 rounded-xl text-ink-500 hover:bg-ink-50 hover:text-senate-600 transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center shrink-0"
          title="Attach documents"
        >
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13" />
          </svg>
        </button>
        <input
          type="file"
          multiple
          ref={fileInputRef}
          onChange={handleFileChange}
          className="hidden"
        />
        <input
          type="text"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="Type your message or attach files..."
          disabled={disabled}
          className="flex-1 min-w-0 px-2 py-3 rounded-xl bg-transparent border-0 text-ink-900 placeholder-ink-400 focus:ring-0 focus:outline-none"
        />
        <button
          type="submit"
          disabled={disabled || !value.trim()}
          className="px-5 py-3 rounded-xl bg-senate-600 text-white font-medium disabled:opacity-50 disabled:cursor-not-allowed hover:bg-senate-700 transition shrink-0"
        >
          Send
        </button>
      </div>
    </form>
  )
}
