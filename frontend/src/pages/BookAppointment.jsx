import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import SlotPicker from '../components/SlotPicker'
import api from '../services/api'

const getTomorrow = () => {
  const d = new Date()
  d.setDate(d.getDate() + 1)
  return d.toISOString().split('T')[0]
}

export default function BookAppointment() {
  const navigate = useNavigate()
  const [specialties, setSpecialties] = useState([])
  const [doctors, setDoctors] = useState([])
  const [specialtyId, setSpecialtyId] = useState('')
  const [doctorId, setDoctorId] = useState('')
  const [date, setDate] = useState(getTomorrow())
  const [slots, setSlots] = useState([])
  const [loadingSlots, setLoadingSlots] = useState(false)
  const [selectedSlot, setSelectedSlot] = useState('')
  const [symptoms, setSymptoms] = useState('')
  const [message, setMessage] = useState({ type: '', text: '' })
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    api.get('/specialties/?active_only=true').then((res) => setSpecialties(res.data))
  }, [])

  useEffect(() => {
    const query = specialtyId ? `?specialty=${specialtyId}` : ''
    api.get(`/doctors/${query}`).then((res) => {
      setDoctors(res.data)
      setDoctorId(res.data[0]?.id ? String(res.data[0].id) : '')
    })
  }, [specialtyId])

  useEffect(() => {
    if (!doctorId || !date) return
    setLoadingSlots(true)
    setSelectedSlot('')
    api
      .get(`/doctors/${doctorId}/slots/?date=${date}`)
      .then((res) => setSlots(res.data.slots || []))
      .catch(() => setSlots([]))
      .finally(() => setLoadingSlots(false))
  }, [doctorId, date])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!selectedSlot) {
      setMessage({ type: 'error', text: 'Vui lòng chọn một khung giờ khám còn trống.' })
      return
    }
    setSubmitting(true)
    setMessage({ type: '', text: '' })
    try {
      await api.post('/appointments/', {
        doctor: Number(doctorId),
        appointment_date: date,
        time_slot: selectedSlot,
        symptoms,
      })
      setMessage({ type: 'success', text: 'Đặt lịch thành công! Vui lòng chờ lễ tân xác nhận.' })
      setTimeout(() => navigate('/patient'), 1200)
    } catch (err) {
      const detail = err.response?.data?.detail || err.response?.data?.[0] || 'Không thể đặt lịch.'
      setMessage({ type: 'error', text: detail })
      // Reload slots in case of 409 Conflict
      api.get(`/doctors/${doctorId}/slots/?date=${date}`).then((res) => setSlots(res.data.slots || []))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto bg-white p-6 sm:p-8 rounded-2xl shadow-sm border border-slate-200">
      <h1 className="text-2xl font-bold text-slate-800 mb-1">Đặt lịch khám trực tuyến</h1>
      <p className="text-sm text-slate-500 mb-6">Chọn chuyên khoa, bác sĩ và khung giờ phù hợp (đặt trước tối thiểu 2 giờ)</p>

      {message.text && (
        <div className={`mb-5 p-3 rounded-lg text-sm ${message.type === 'success' ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-700'}`}>
          {message.text}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-5">
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">1. Chọn Chuyên khoa</label>
            <select value={specialtyId} onChange={(e) => setSpecialtyId(e.target.value)} className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white">
              <option value="">Tất cả chuyên khoa</option>
              {specialties.map((s) => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">2. Chọn Bác sĩ</label>
            <select required value={doctorId} onChange={(e) => setDoctorId(e.target.value)} className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white">
              {doctors.map((d) => (
                <option key={d.id} value={d.id}>{d.full_name} ({d.specialty_name})</option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">3. Chọn Ngày khám</label>
          <input type="date" required value={date} min={new Date().toISOString().split('T')[0]} onChange={(e) => setDate(e.target.value)} className="px-3 py-2 border border-slate-300 rounded-lg" />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-2">4. Chọn Khung giờ còn trống</label>
          <SlotPicker slots={slots} selectedSlot={selectedSlot} onSelect={setSelectedSlot} loading={loadingSlots} />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">5. Triệu chứng / Lý do khám</label>
          <textarea required rows={3} value={symptoms} onChange={(e) => setSymptoms(e.target.value)} className="w-full px-3 py-2 border border-slate-300 rounded-lg" placeholder="Mô tả ngắn gọn triệu chứng của bạn..." />
        </div>

        <button type="submit" disabled={submitting} className="w-full sm:w-auto px-6 py-2.5 rounded-lg bg-teal-600 hover:bg-teal-700 text-white font-semibold disabled:opacity-50">
          {submitting ? 'Đang gửi yêu cầu...' : 'Xác nhận đặt lịch'}
        </button>
      </form>
    </div>
  )
}
