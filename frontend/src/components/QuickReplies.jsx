function QuickReplies({ replies, onSelect }) {
  return (
    <div className="flex flex-wrap gap-2 mt-2">
      {replies.map((r, i) => (
        <button
          key={i}
          onClick={() => onSelect(r.payload)}
          className="px-4 py-2 rounded-xl bg-senate-100 text-senate-800 text-sm font-medium hover:bg-senate-200 transition border border-senate-200/80"
        >
          {r.label}
        </button>
      ))}
    </div>
  )
}

export default QuickReplies
