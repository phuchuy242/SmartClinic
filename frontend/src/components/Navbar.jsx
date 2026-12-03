import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

const ROLE_LABELS = {
  PATIENT: 'Bệnh nhân',
  DOCTOR: 'Bác sĩ',
  RECEPTIONIST: 'Lễ tân',
  ADMIN: 'Quản trị viên',
}

export default function Navbar({ user, onLogout }) {
  const navigate = useNavigate()
  const [upstream, setUpstream] = useState('')

  useEffect(() => {
    const handler = (e) => setUpstream(e.detail)
    window.addEventListener('upstream-server', handler)
    return () => window.removeEventListener('upstream-server', handler)
  }, [])

  const handleLogout = () => {
    onLogout()
    navigate('/login')
  }

  return (
    <nav className="bg-white border-b border-slate-200 sticky top-0 z-30">
      <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
        <div className="flex items-center gap-6">
          <Link to="/" className="text-xl font-bold text-teal-600 flex items-center gap-2">
            <span className="w-8 h-8 rounded-lg bg-teal-600 text-white flex items-center justify-center text-sm">SC</span>
            SmartClinic
          </Link>

          {user && (
            <div className="hidden md:flex items-center gap-4 text-sm font-medium text-slate-600">
              {user.role === 'PATIENT' && (
                <>
                  <Link to="/book" className="hover:text-teal-600">Đặt lịch khám</Link>
                  <Link to="/patient" className="hover:text-teal-600">Lịch hẹn của tôi</Link>
                </>
              )}
              {user.role === 'RECEPTIONIST' && (
                <Link to="/receptionist" className="hover:text-teal-600">Điều phối lịch hẹn</Link>
              )}
              {user.role === 'DOCTOR' && (
                <Link to="/doctor" className="hover:text-teal-600">Lịch khám bác sĩ</Link>
              )}
              {user.role === 'ADMIN' && (
                <Link to="/admin" className="hover:text-teal-600">Thống kê & Quản trị</Link>
              )}
            </div>
          )}
        </div>

        <div className="flex items-center gap-3">
          {upstream && (
            <span className="hidden sm:inline-block text-xs px-2 py-1 rounded bg-slate-100 text-slate-500 font-mono">
              Node: {upstream}
            </span>
          )}
          {user ? (
            <>
              <div className="text-right hidden sm:block">
                <div className="text-sm font-semibold text-slate-800">{user.full_name}</div>
                <div className="text-xs text-teal-600 font-medium">{ROLE_LABELS[user.role] || user.role}</div>
              </div>
              <button
                onClick={handleLogout}
                className="px-3 py-1.5 text-sm rounded-lg border border-slate-300 hover:bg-slate-100 text-slate-700"
              >
                Đăng xuất
              </button>
            </>
          ) : (
            <div className="flex items-center gap-2">
              <Link to="/login" className="px-3 py-1.5 text-sm font-medium text-slate-700 hover:text-teal-600">
                Đăng nhập
              </Link>
              <Link to="/register" className="px-3 py-1.5 text-sm font-medium rounded-lg bg-teal-600 text-white hover:bg-teal-700">
                Đăng ký
              </Link>
            </div>
          )}
        </div>
      </div>
    </nav>
  )
}
