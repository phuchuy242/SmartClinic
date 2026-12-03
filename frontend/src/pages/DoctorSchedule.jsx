import { useEffect, useState } from 'react'
import api from '../services/api'

export default function DoctorSchedule() {
  const [appointments, setAppointments] = useState([])
  const [activeAppt, setActiveAppt] = useState(null)
  const [diagnosis, setDiagnosis] = useState('')
  const [prescription, setPrescription] = useState('')
  const [error, setError] = useState('')

  const load = () => {
    api.get('/appointments/').then((res) => setAppointments(res.data))
  }

  useEffect(() => {
    load()
  }, [])

  const openExamine = (appt) => {
    setActiveAppt(appt)
    setDiagnosis(appt.diagnosis || '')
    setPrescription(appt.prescription || '')
    setError('')
  }

  const handleComplete = async (e) => {
    e.preventDefault()
    try {
      await api.patch(`/appointments/${activeAppt.id}/complete/`, { diagnosis, prescription })
      setActiveAppt(null)
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Không thể cập nhật kết quả khám.')
    }
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Lịch khám của Bác sĩ</h1>
        <p className="text-sm text-slate-500">Danh sách bệnh nhân đã xác nhận và cập nhật chẩn đoán, đơn thuốc</p>
      </div>

      <div className="grid gap-4">
        {appointments.map((a) => (
          <div key={a.id} className="bg-white p-5 rounded-xl border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <span className="font-semibold text-slate-800">{a.patient_name}</span>
                <span className="text-xs px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 font-semibold">{a.status}</span>
              </div>
              <div className="text-sm text-slate-600">
                Ngày: <strong>{a.appointment_date}</strong> | Giờ: <strong>{a.time_slot?.slice(0, 5)}</strong>
              </div>
              <div className="text-sm text-slate-600">Triệu chứng: {a.symptoms}</div>
              {a.diagnosis && (
                <div className="text-sm text-emerald-700">Chẩn đoán: {a.diagnosis} | Đơn thuốc: {a.prescription}</div>
              )}
            </div>

            {a.status === 'CONFIRMED' && (
              <button
                onClick={() => openExamine(a)}
                className="px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold hover:bg-teal-700 self-start sm:self-center"
              >
                Khám & Ghi kết quả
              </button>
            )}
          </div>
        ))}
        {appointments.length === 0 && (
          <div className="bg-white p-8 rounded-xl border text-center text-slate-500">Chưa có bệnh nhân nào được phân công.</div>
        )}
      </div>

      {activeAppt && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 space-y-4">
            <h2 className="text-lg font-bold text-slate-800">Kết quả khám - {activeAppt.patient_name}</h2>
            {error && <div className="p-2 bg-red-50 text-red-700 text-sm rounded">{error}</div>}
            <form onSubmit={handleComplete} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Chẩn đoán bệnh</label>
                <textarea required rows={3} value={diagnosis} onChange={(e) => setDiagnosis(e.target.value)} className="w-full px-3 py-2 border rounded-lg" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Đơn thuốc & Lời dặn</label>
                <textarea rows={3} value={prescription} onChange={(e) => setPrescription(e.target.value)} className="w-full px-3 py-2 border rounded-lg" />
              </div>
              <div className="flex justify-end gap-2">
                <button type="button" onClick={() => setActiveAppt(null)} className="px-4 py-2 rounded-lg border text-slate-600">Hủy</button>
                <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 text-white font-semibold">Hoàn thành ca khám</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
