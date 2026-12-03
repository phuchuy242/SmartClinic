import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'

const STATUS_STYLE = {
  PENDING: 'bg-amber-100 text-amber-800',
  CONFIRMED: 'bg-blue-100 text-blue-800',
  CANCELLED: 'bg-slate-200 text-slate-600',
  COMPLETED: 'bg-emerald-100 text-emerald-800',
}

export default function PatientDashboard() {
  const [appointments, setAppointments] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadAppointments = () => {
    setLoading(true)
    api.get('/appointments/my/')
      .then((res) => setAppointments(res.data))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    loadAppointments()
  }, [])

  const handleCancel = async (id) => {
    setError('')
    try {
      await api.patch(`/appointments/${id}/cancel/`, { cancel_reason: 'Bệnh nhân chủ động hủy' })
      loadAppointments()
    } catch (err) {
      setError(err.response?.data?.detail || 'Không thể hủy lịch hẹn này.')
    }
  }

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Lịch hẹn & Hồ sơ khám của tôi</h1>
          <p className="text-sm text-slate-500">Theo dõi trạng thái lịch hẹn và kết quả chẩn đoán từ bác sĩ</p>
        </div>
        <Link to="/book" className="px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold hover:bg-teal-700">
          + Đặt lịch mới
        </Link>
      </div>

      {error && <div className="p-3 rounded-lg bg-red-50 text-red-700 text-sm">{error}</div>}

      {loading ? (
        <div className="text-slate-500">Đang tải dữ liệu...</div>
      ) : appointments.length === 0 ? (
        <div className="bg-white p-8 rounded-xl border text-center text-slate-500">Bạn chưa có lịch hẹn nào.</div>
      ) : (
        <div className="grid gap-4">
          {appointments.map((a) => (
            <div key={a.id} className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-slate-800">{a.doctor_name}</span>
                  <span className="text-xs text-slate-500">({a.specialty_name})</span>
                  <span className={`text-xs px-2.5 py-0.5 rounded-full font-semibold ${STATUS_STYLE[a.status]}`}>
                    {a.status}
                  </span>
                </div>
                <div className="text-sm text-slate-600">
                  Ngày: <strong>{a.appointment_date}</strong> | Giờ: <strong>{a.time_slot?.slice(0, 5)}</strong>
                </div>
                <div className="text-sm text-slate-600">Triệu chứng: {a.symptoms}</div>
                {a.status === 'COMPLETED' && (
                  <div className="mt-2 p-3 rounded-lg bg-emerald-50 text-sm text-emerald-900 space-y-1">
                    <div><strong>Chẩn đoán:</strong> {a.diagnosis}</div>
                    <div><strong>Đơn thuốc / Lời dặn:</strong> {a.prescription}</div>
                  </div>
                )}
                {a.status === 'CANCELLED' && a.cancel_reason && (
                  <div className="text-xs text-red-600">Lý do hủy: {a.cancel_reason}</div>
                )}
              </div>

              {(a.status === 'PENDING' || a.status === 'CONFIRMED') && (
                <button
                  onClick={() => handleCancel(a.id)}
                  className="px-3 py-1.5 text-sm rounded-lg border border-red-300 text-red-600 hover:bg-red-50 self-start sm:self-center"
                >
                  Hủy lịch
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
