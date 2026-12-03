import { useEffect, useState } from 'react'
import api from '../services/api'

export default function AdminStats() {
  const [stats, setStats] = useState(null)

  useEffect(() => {
    api.get('/dashboard/stats/').then((res) => setStats(res.data))
  }, [])

  if (!stats) return <div className="text-slate-500">Đang tải thống kê...</div>

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">Bảng thống kê Quản trị viên</h1>
        <p className="text-sm text-slate-500">Tổng quan hoạt động đặt lịch và lượt khám toàn phòng khám</p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-white p-5 rounded-xl border border-slate-200">
          <div className="text-xs text-slate-500 uppercase font-semibold">Tổng lịch hẹn</div>
          <div className="text-3xl font-bold text-teal-600 mt-1">{stats.summary.total_appointments}</div>
        </div>
        <div className="bg-white p-5 rounded-xl border border-slate-200">
          <div className="text-xs text-slate-500 uppercase font-semibold">Bệnh nhân</div>
          <div className="text-3xl font-bold text-blue-600 mt-1">{stats.summary.total_patients}</div>
        </div>
        <div className="bg-white p-5 rounded-xl border border-slate-200">
          <div className="text-xs text-slate-500 uppercase font-semibold">Bác sĩ</div>
          <div className="text-3xl font-bold text-emerald-600 mt-1">{stats.summary.total_doctors}</div>
        </div>
        <div className="bg-white p-5 rounded-xl border border-slate-200">
          <div className="text-xs text-slate-500 uppercase font-semibold">Chuyên khoa</div>
          <div className="text-3xl font-bold text-purple-600 mt-1">{stats.summary.total_specialties}</div>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-white p-5 rounded-xl border border-slate-200">
          <h2 className="font-bold text-slate-800 mb-3">Lịch hẹn theo trạng thái</h2>
          <div className="space-y-2 text-sm">
            {Object.entries(stats.status_breakdown).map(([status, count]) => (
              <div key={status} className="flex justify-between items-center py-1.5 border-b last:border-0">
                <span className="font-medium text-slate-700">{status}</span>
                <span className="font-bold text-slate-900">{count}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200">
          <h2 className="font-bold text-slate-800 mb-3">Lượt khám theo Chuyên khoa</h2>
          <div className="space-y-2 text-sm">
            {stats.by_specialty.map((sp) => (
              <div key={sp.id} className="flex justify-between items-center py-1.5 border-b last:border-0">
                <span className="font-medium text-slate-700">{sp.name}</span>
                <span className="font-bold text-teal-700">{sp.total_appointments} lượt</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
