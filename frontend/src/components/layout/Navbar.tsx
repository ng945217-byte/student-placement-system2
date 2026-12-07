import { useState, useRef, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  GraduationCap,
  LogOut,
  User as UserIcon,
  Settings,
  Bell,
  Menu,
  ShieldCheck,
  ChevronDown,
  Sparkles,
} from 'lucide-react'
import { useAuth } from '../../store/authStore'
import { DEMO_ADMIN, DEMO_STUDENT } from '../../api/authService'
import { BrandLogo } from '../common/BrandLogo'

interface NavbarProps {
  onToggleSidebar?: () => void
  isSidebarOpen?: boolean
}

export function Navbar({ onToggleSidebar }: NavbarProps) {
  const { user, login, logout } = useAuth()
  const navigate = useNavigate()
  const [isProfileOpen, setIsProfileOpen] = useState(false)
  const [showNotificationToast, setShowNotificationToast] = useState(false)

  const profileRef = useRef<HTMLDivElement | null>(null)
  const notificationRef = useRef<HTMLDivElement | null>(null)

  // Close dropdowns on outside click
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (profileRef.current && !profileRef.current.contains(event.target as Node)) {
        setIsProfileOpen(false)
      }
      if (notificationRef.current && !notificationRef.current.contains(event.target as Node)) {
        setShowNotificationToast(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  const handleLogout = () => {
    logout()
    setIsProfileOpen(false)
    navigate('/login')
  }

  const handleRoleSwitch = (targetRole: 'student' | 'admin') => {
    if (targetRole === 'admin') {
      login('demo-admin-token', DEMO_ADMIN)
      navigate('/admin/dashboard')
    } else {
      login('demo-student-token', DEMO_STUDENT)
      navigate('/student/dashboard')
    }
    setIsProfileOpen(false)
  }

  return (
    <header className="sticky top-0 z-40 w-full glass-nav shadow-xs select-none overscroll-none">
      <div className="flex h-16 items-center justify-between px-4 sm:px-6 max-w-7xl mx-auto w-full">
        {/* Left: Mobile Toggle & Brand Logo */}
        <div className="flex items-center gap-3">
          {user && (
            <button
              type="button"
              onClick={onToggleSidebar}
              className="lg:hidden w-10 h-10 flex items-center justify-center rounded-xl text-slate-600 hover:bg-slate-100 hover:text-slate-900 transition-all duration-180 active:scale-95 focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
              aria-label="Toggle navigation drawer"
            >
              <Menu className="w-5.5 h-5.5" strokeWidth={1.85} />
            </button>
          )}

          <Link
            to="/"
            className="outline-none focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none rounded-xl p-1"
          >
            <BrandLogo size="md" showTagline={true} />
          </Link>
        </div>

        {/* Center / Right: Quick Navigation or Role Switcher */}
        {user ? (
          <div className="flex items-center gap-3.5">
            {/* Quick Demo Switcher Pill */}
            <div className="hidden md:flex items-center bg-slate-100/90 p-1 rounded-xl border border-slate-200/90 text-xs shadow-2xs">
              <button
                type="button"
                onClick={() => handleRoleSwitch('student')}
                className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg font-semibold transition-all duration-180 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none group/switch ${
                  user.role === 'student'
                    ? 'bg-white text-slate-900 shadow-xs ring-1 ring-slate-200/60'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/50'
                }`}
              >
                <GraduationCap className="w-4.5 h-4.5 text-blue-600 group-hover/switch:scale-110 transition-transform duration-180" strokeWidth={1.85} />
                Student Portal
              </button>
              <button
                type="button"
                onClick={() => handleRoleSwitch('admin')}
                className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg font-semibold transition-all duration-180 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none group/switch ${
                  user.role === 'admin' || user.role === 'tpo'
                    ? 'bg-white text-slate-900 shadow-xs ring-1 ring-slate-200/60'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/50'
                }`}
              >
                <ShieldCheck className="w-4.5 h-4.5 text-indigo-600 group-hover/switch:scale-110 transition-transform duration-180" strokeWidth={1.85} />
                TPO Admin
              </button>
            </div>

            {/* Notification Bell Dropdown */}
            <div className="relative" ref={notificationRef}>
              <button
                type="button"
                className="relative w-10 h-10 flex items-center justify-center rounded-xl text-slate-500 hover:text-slate-900 hover:bg-slate-100/90 transition-all duration-180 active:scale-95 focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none group/bell"
                title="Placement cycle announcements"
                onClick={() => setShowNotificationToast(!showNotificationToast)}
              >
                <Bell className="w-5.5 h-5.5 transition-transform duration-180 group-hover/bell:scale-110" strokeWidth={1.85} />
                <span className="absolute top-2 right-2 flex h-2.5 w-2.5">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75" />
                  <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-blue-600 ring-2 ring-white" />
                </span>
              </button>

              {showNotificationToast && (
                <div className="absolute right-0 mt-2 w-80 rounded-2xl bg-white p-4 shadow-xl ring-1 ring-slate-900/10 border border-slate-100 z-50 animate-in fade-in slide-in-from-top-2 duration-150">
                  <div className="flex items-center justify-between pb-2 border-b border-slate-100 mb-3">
                    <span className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                      Live Announcements
                    </span>
                    <span className="text-[10px] font-semibold bg-blue-50 text-blue-700 px-2 py-0.5 rounded-full border border-blue-100">
                      Active Cycle
                    </span>
                  </div>
                  <div className="space-y-2 text-xs text-slate-600">
                    <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-100 hover:bg-blue-50/50 hover:border-blue-100 transition-colors">
                      <p className="font-semibold text-slate-800">Campus Drive Registration Open</p>
                      <p className="text-[11px] text-slate-500 mt-0.5">
                        Senior semester recruitment rounds initialized. Verify profile readiness in your workspace.
                      </p>
                    </div>
                    <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-100 hover:bg-blue-50/50 hover:border-blue-100 transition-colors">
                      <p className="font-semibold text-slate-800">ML Model Engine Ready</p>
                      <p className="text-[11px] text-slate-500 mt-0.5">
                        Champion classification pipeline with SHAP explanation attribution is operational.
                      </p>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Profile Dropdown */}
            <div className="relative" ref={profileRef}>
              <button
                type="button"
                onClick={() => setIsProfileOpen(!isProfileOpen)}
                className="flex items-center gap-3 p-1.5 pr-2.5 rounded-xl hover:bg-slate-100/90 transition-all duration-180 group border border-transparent hover:border-slate-200/80 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
                aria-expanded={isProfileOpen}
                aria-haspopup="true"
              >
                <div className="w-9.5 h-9.5 rounded-xl bg-gradient-to-tr from-slate-900 via-slate-800 to-indigo-950 text-white flex items-center justify-center font-bold text-sm ring-2 ring-slate-200/80 shadow-xs group-hover:scale-105 group-hover:ring-blue-300 transition-all duration-180">
                  {user.full_name?.charAt(0) || user.email?.charAt(0).toUpperCase() || 'U'}
                </div>
                <div className="text-left hidden lg:block">
                  <p className="text-xs font-bold text-slate-800 leading-tight group-hover:text-slate-900 transition-colors">
                    {user.full_name || user.email || 'User'}
                  </p>
                  <p className="text-[10px] text-slate-500 font-semibold uppercase tracking-wider">
                    {user.role === 'admin' || user.role === 'tpo' ? 'TPO Administrator' : 'B.Tech Student'}
                  </p>
                </div>
                <ChevronDown className={`w-4 h-4 text-slate-400 transition-transform duration-180 ${isProfileOpen ? 'rotate-180' : ''}`} />
              </button>

              {isProfileOpen && (
                <div
                  className="absolute right-0 mt-2 w-64 rounded-2xl bg-white p-2 shadow-xl ring-1 ring-slate-900/10 border border-slate-100 z-50 divide-y divide-slate-100 animate-in fade-in slide-in-from-top-2 duration-150"
                >
                  <div className="px-3.5 py-3">
                    <p className="text-xs font-bold text-slate-900">{user.full_name || user.email || 'User'}</p>
                    <p className="text-[11px] text-slate-500 truncate mt-0.5">{user.email}</p>
                    <span className="mt-2 inline-flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 border border-slate-200/80">
                      <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
                      Role: {user.role}
                    </span>
                  </div>

                  <div className="py-1.5 space-y-0.5">
                    <Link
                      to={user.role === 'admin' || user.role === 'tpo' ? '/admin/settings' : '/student/settings'}
                      onClick={() => setIsProfileOpen(false)}
                      className="flex items-center gap-3 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-100/90 hover:text-slate-900 rounded-xl transition-all duration-150 group/item focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
                    >
                      <Settings className="w-4.5 h-4.5 text-slate-500 group-hover/item:text-slate-800 group-hover/item:scale-110 group-hover/item:translate-x-0.5 transition-all duration-150" strokeWidth={1.85} />
                      Account Settings
                    </Link>
                    <Link
                      to={user.role === 'admin' || user.role === 'tpo' ? '/admin/dashboard' : '/student/profile'}
                      onClick={() => setIsProfileOpen(false)}
                      className="flex items-center gap-3 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-100/90 hover:text-slate-900 rounded-xl transition-all duration-150 group/item focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
                    >
                      <UserIcon className="w-4.5 h-4.5 text-slate-500 group-hover/item:text-slate-800 group-hover/item:scale-110 group-hover/item:translate-x-0.5 transition-all duration-150" strokeWidth={1.85} />
                      {user.role === 'admin' || user.role === 'tpo' ? 'Administrative Dashboard' : 'Academic Profile'}
                    </Link>
                    {user.role === 'student' && (
                      <Link
                        to="/student/prediction"
                        onClick={() => setIsProfileOpen(false)}
                        className="flex items-center gap-3 px-3 py-2 text-xs font-semibold text-blue-700 bg-blue-50/50 hover:bg-blue-100/70 rounded-xl transition-all duration-150 group/item focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:outline-none"
                      >
                        <Sparkles className="w-4.5 h-4.5 text-blue-600 group-hover/item:scale-110 transition-transform duration-150" strokeWidth={1.85} />
                        Run Placement ML Prediction
                      </Link>
                    )}
                  </div>

                  {/* Mobile Role Switcher inside menu */}
                  <div className="py-1.5 md:hidden">
                    <button
                      type="button"
                      onClick={() => handleRoleSwitch(user.role === 'admin' ? 'student' : 'admin')}
                      className="w-full flex items-center gap-2.5 px-3 py-2 text-xs text-blue-600 hover:bg-blue-50 rounded-xl font-bold transition-all duration-150 active:scale-[0.98]"
                    >
                      <Sparkles className="w-4 h-4" />
                      Switch to {user.role === 'admin' ? 'Student' : 'Admin'} Mode
                    </button>
                  </div>

                  <div className="pt-1.5">
                    <button
                      type="button"
                      onClick={handleLogout}
                      className="w-full flex items-center gap-3 px-3 py-2 text-xs font-semibold text-rose-600 hover:bg-rose-50 rounded-xl transition-all duration-150 active:scale-[0.98] group/logout focus-visible:ring-2 focus-visible:ring-rose-500 focus-visible:outline-none"
                    >
                      <LogOut className="w-4.5 h-4.5 group-hover/logout:translate-x-0.5 transition-transform duration-150" strokeWidth={1.85} />
                      Sign Out
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        ) : (
          <div className="flex items-center gap-3">
            <Link
              to="/login"
              className="px-4 py-2 text-xs font-bold text-slate-700 hover:text-slate-900 rounded-xl hover:bg-slate-100/80 transition-all duration-180 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
            >
              Sign In
            </Link>
            <Link
              to="/register"
              className="px-4 py-2 text-xs font-bold text-white bg-slate-900 hover:bg-slate-800 rounded-xl shadow-xs transition-all duration-180 hover:-translate-y-0.5 hover:shadow-md active:translate-y-0 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
            >
              Student Register
            </Link>
          </div>
        )}
      </div>
    </header>
  )
}
