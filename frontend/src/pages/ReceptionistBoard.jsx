import { useEffect, useState } from 'react'
import api from '../services/api'

const STATUS_STYLE = {
  PENDING: 'bg-amber-100 text-amber-800',
  CONFIRMED: 'bg-blue-100 text-blue-800',
  CANCELLED: 'bg-slate-200 text-slate-600',
  COMPLETED: 'bg-emerald-100 text-emerald-800',
}

export default function ReceptionistBoard() {
  const [appointments, setAppointments] = useState([])
  const [filter, setFilter] = useState('PENDING')
  const [error, setError] = useState('')

  const load = () => {
    const q = filter ? `?status=${filter}` : ''
    api.get(`/appointments/${q}`).then((res) => setAppointments(res.data))
  }

  useEffect(() => {
    load()
  }, [filter])

  const handleConfirm = async (id) => {
    setError('')
    try {
      await api.patch(`/appointments/${id}/confirm/`)
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Không thể xác nhận.')
    }
  }

  const handleCancel = async (id) => {
    const reason = window.prompt('Nhập lý do từ chối / hủy lịch:', 'Bác sĩ bận đột xuất')
    if (reason === null) return
    setError('')
    try {
      await api.patch(`/appointments/${id}/cancel/`, { cancel_reason: reason })
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Không thể hủy.')
    }
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Bảng điều phối Lễ tân</h1>
          <p className="text-sm text-slate-500">Tiếp nhận, xác nhận hoặc từ chối yêu cầu đặt lịch khám</p>
        </div>
        <div className="flex gap-2">
          {['PENDING', 'CONFIRMED', 'COMPLETED', 'CANCELLED', ''].map((st) => (
            <button
              key={st || 'ALL'}
              onClick={() => setFilter(st)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold border ${
                filter === st ? 'bg-teal-600 text-white border-teal-600' : 'bg-white text-slate-600 border-slate-300'
              }`}
            >
              {st || 'Tất cả'}
            </button>
          ))}
        </div>
      </div>

      {error && <div className="p-3 rounded-lg bg-red-50 text-red-700 text-sm">{error}</div>}

      <div className="bg-white rounded-xl border border-slate-200 overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 text-slate-600 border-b">
            <tr>
              <th className="p-3">Bệnh nhân</th>
              <th className="p-3">Bác sĩ / Khoa</th>
              <th className="p-3">Ngày & Giờ</th>
              <th className="p-3">Triệu chứng</th>
              <th className="p-3">Trạng thái</th>
              <th className="p-3 text-right">Thao tác</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {appointments.map((a) => (
              <tr key={a.id} className="hover:bg-slate-50">
                <td className="p-3">
                  <div className="font-semibold text-slate-800">{a.patient_name}</div>
                  <div className="text-xs text-slate-500">{a.patient_phone}</div>
                </td>
                <td className="p-3">
                  <div className="font-medium">{a.doctor_name}</div>
                  <div className="text-xs text-slate-500">{a.specialty_name}</div>
                </td>
                <td className="p-3">
                  <div>{a.appointment_date}</div>
                  <div className="text-xs font-mono text-teal-700">{a.time_slot?.slice(0, 5)}</div>
                </td>
                <td className="p-3 max-w-xs truncate">{a.symptoms}</td>
                <td className="p-3">
                  <span className={`text-xs px-2 py-0.5 rounded-full font-semibold ${STATUS_STYLE[a.status]}`}>{a.status}</span>
                </td>
                <td className="p-3 text-right space-x-2">
                  {a.status === 'PENDING' && (
                    <button onClick={() => handleConfirm(a.id)} className="px-3 py-1 rounded bg-teal-600 text-white text-xs font-semibold hover:bg-teal-700">
                      Xác nhận
                    </button>
                  )}
                  {(a.status === 'PENDING' || a.status === 'CONFIRMED') && (
                    <button onClick={() => handleCancel(a.id)} className="px-3 py-1 rounded border border-red-300 text-red-600 text-xs font-semibold hover:bg-red-50">
                      Hủy / Từ chối
                    </button>
                  )}
                </td>
              </tr>
            ))}
            {appointments.length === 0 && (
              <tr><td colSpan={6} className="p-6 text-center text-slate-500">Không có lịch hẹn nào.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
