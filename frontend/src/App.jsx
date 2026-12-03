import { useState } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Navbar from './components/Navbar'
import ProtectedRoute from './components/ProtectedRoute'
import AdminStats from './pages/AdminStats'
import BookAppointment from './pages/BookAppointment'
import DoctorSchedule from './pages/DoctorSchedule'
import Login from './pages/Login'
import PatientDashboard from './pages/PatientDashboard'
import ReceptionistBoard from './pages/ReceptionistBoard'
import Register from './pages/Register'

const getStoredUser = () => {
  try {
    const raw = localStorage.getItem('user')
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export default function App() {
  const [user, setUser] = useState(getStoredUser)

  const handleLogout = () => {
    localStorage.clear()
    setUser(null)
  }

  const defaultRoute = () => {
    if (!user) return '/login'
    if (user.role === 'PATIENT') return '/book'
    if (user.role === 'RECEPTIONIST') return '/receptionist'
    if (user.role === 'DOCTOR') return '/doctor'
    if (user.role === 'ADMIN') return '/admin'
    return '/login'
  }

  return (
    <BrowserRouter>
      <div className="min-h-screen flex flex-col">
        <Navbar user={user} onLogout={handleLogout} />
        <main className="flex-1 max-w-6xl w-full mx-auto px-4 py-6">
          <Routes>
            <Route path="/" element={<Navigate to={defaultRoute()} replace />} />
            <Route path="/login" element={<Login onLogin={setUser} />} />
            <Route path="/register" element={<Register onLogin={setUser} />} />
            <Route
              path="/book"
              element={
                <ProtectedRoute user={user} allowedRoles={['PATIENT']}>
                  <BookAppointment />
                </ProtectedRoute>
              }
            />
            <Route
              path="/patient"
              element={
                <ProtectedRoute user={user} allowedRoles={['PATIENT']}>
                  <PatientDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/receptionist"
              element={
                <ProtectedRoute user={user} allowedRoles={['RECEPTIONIST', 'ADMIN']}>
                  <ReceptionistBoard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/doctor"
              element={
                <ProtectedRoute user={user} allowedRoles={['DOCTOR']}>
                  <DoctorSchedule />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin"
              element={
                <ProtectedRoute user={user} allowedRoles={['ADMIN']}>
                  <AdminStats />
                </ProtectedRoute>
              }
            />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}
