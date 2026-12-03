export default function SlotPicker({ slots, selectedSlot, onSelect, loading }) {
  if (loading) {
    return <div className="text-sm text-slate-500 py-4">Đang tải khung giờ trống...</div>
  }
  if (!slots || slots.length === 0) {
    return <div className="text-sm text-amber-600 bg-amber-50 p-3 rounded-lg">Bác sĩ chưa có lịch làm việc trong ngày này.</div>
  }

  return (
    <div className="grid grid-cols-3 sm:grid-cols-4 md:grid-cols-6 gap-2">
      {slots.map((slot) => {
        const active = selectedSlot === slot.time
        return (
          <button
            key={slot.time}
            type="button"
            disabled={!slot.available}
            title={slot.reason || 'Khung giờ còn trống'}
            onClick={() => onSelect(slot.time)}
            className={`py-2 px-3 rounded-lg text-sm font-medium border transition ${
              !slot.available
                ? 'bg-slate-100 text-slate-400 border-slate-200 cursor-not-allowed line-through'
                : active
                ? 'bg-teal-600 text-white border-teal-600 shadow-sm'
                : 'bg-white text-slate-700 border-slate-300 hover:border-teal-500 hover:text-teal-600'
            }`}
          >
            {slot.label}
          </button>
        )
      })}
    </div>
  )
}
