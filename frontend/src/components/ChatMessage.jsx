function ChatMessage({ message }) {
  const isUser = message.role === 'user'
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 ${
          isUser
            ? 'bg-senate-600 text-white rounded-br-md'
            : 'bg-white text-ink-800 shadow-md border border-ink-100 rounded-bl-md'
        }`}
      >
        <div className="chat-message whitespace-pre-wrap text-[15px] leading-relaxed">
          {message.content.split(/\*\*(.*?)\*\*/g).map((part, i) =>
            i % 2 === 1 ? <strong key={i}>{part}</strong> : part
          )}
        </div>
        {message.application_id && (
          <div className="mt-2 pt-2 border-t border-ink-200/50 text-sm text-ink-600">
            Application ID: <strong>{message.application_id}</strong>
            {message.status && ` · Status: ${message.status}`}
          </div>
        )}
      </div>
    </div>
  )
}

export default ChatMessage
