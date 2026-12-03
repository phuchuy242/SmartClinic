import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import api from '../services/api'

const ROLE_HOME = {
  PATIENT: '/book',
  RECEPTIONIST: '/receptionist',
  DOCTOR: '/doctor',
  ADMIN: '/admin',
}

export default function Login({ onLogin }) {
  const navigate = useNavigate()
  const [form, setForm] = useState({ username: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const submitLogin = async (username, password) => {
    setError('')
    setLoading(true)
    try {
      const { data } = await api.post('/auth/login/', { username, password })
      localStorage.setItem('access_token', data.access)
      localStorage.setItem('refresh_token', data.refresh)
      localStorage.setItem('user', JSON.stringify(data.user))
      onLogin(data.user)
      navigate(ROLE_HOME[data.user.role] || '/')
    } catch (err) {
      setError(err.response?.data?.non_field_errors?.[0] || 'Đăng nhập thất bại. Vui lòng kiểm tra lại.')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    submitLogin(form.username, form.password)
  }

  return (
    <div className="max-w-md mx-auto mt-10 bg-white p-8 rounded-2xl shadow-sm border border-slate-200">
      <h1 className="text-2xl font-bold text-slate-800 mb-2">Đăng nhập SmartClinic</h1>
      <p className="text-sm text-slate-500 mb-6">Hệ thống đặt lịch khám bệnh trực tuyến</p>

      {error && <div className="mb-4 p-3 rounded-lg bg-red-50 text-red-700 text-sm">{error}</div>}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Tên đăng nhập</label>
          <input
            type="text"
            required
            value={form.username}
            onChange={(e) => setForm({ ...form, username: e.target.value })}
            className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-500"
            placeholder="Nhập username"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Mật khẩu</label>
          <input
            type="password"
            required
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-500"
            placeholder="••••••"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full py-2.5 rounded-lg bg-teal-600 hover:bg-teal-700 text-white font-semibold disabled:opacity-50"
        >
          {loading ? 'Đang xử lý...' : 'Đăng nhập'}
        </button>
      </form>

      <div className="mt-6 pt-5 border-t border-slate-200">
        <p className="text-xs font-semibold text-slate-500 uppercase mb-2">Tài khoản Demo nhanh (mật khẩu: password123)</p>
        <div className="grid grid-cols-2 gap-2 text-xs">
          <button type="button" onClick={() => submitLogin('benhnhan1', 'password123')} className="p-2 rounded border hover:bg-slate-50 text-left">
            <div className="font-semibold text-teal-700">Bệnh nhân</div>
            <div className="text-slate-500">benhnhan1</div>
          </button>
          <button type="button" onClick={() => submitLogin('letan', 'password123')} className="p-2 rounded border hover:bg-slate-50 text-left">
            <div className="font-semibold text-blue-700">Lễ tân</div>
            <div className="text-slate-500">letan</div>
          </button>
          <button type="button" onClick={() => submitLogin('bacsi1', 'password123')} className="p-2 rounded border hover:bg-slate-50 text-left">
            <div className="font-semibold text-emerald-700">Bác sĩ</div>
            <div className="text-slate-500">bacsi1</div>
          </button>
          <button type="button" onClick={() => submitLogin('admin', 'password123')} className="p-2 rounded border hover:bg-slate-50 text-left">
            <div className="font-semibold text-purple-700">Quản trị viên</div>
            <div className="text-slate-500">admin</div>
          </button>
        </div>
      </div>

      <p className="mt-5 text-center text-sm text-slate-600">
        Chưa có tài khoản? <Link to="/register" className="text-teal-600 font-semibold hover:underline">Đăng ký bệnh nhân</Link>
      </p>
    </div>
  )
}
