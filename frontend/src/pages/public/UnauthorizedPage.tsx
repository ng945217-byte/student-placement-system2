import { Link } from 'react-router-dom'
import { ShieldAlert, ArrowLeft, Home } from 'lucide-react'
import { useAuth } from '../../store/authStore'
import { BrandLogo } from '../../components/common/BrandLogo'

export default function UnauthorizedPage() {
  const { user } = useAuth()
  const dashboardPath = user?.role === 'admin' ? '/admin/dashboard' : '/student/dashboard'

  return (
    <div className="min-h-screen bg-slate-50/70 flex flex-col justify-center items-center px-4 sm:px-6 lg:px-8 text-center font-sans antialiased">
      <div className="mb-6">
        <Link to="/" className="inline-block outline-none focus-visible:ring-2 focus-visible:ring-slate-900 rounded-2xl p-1">
          <BrandLogo size="md" showTagline={false} />
        </Link>
      </div>

      <div className="w-18 h-18 rounded-3xl bg-rose-50 border border-rose-200/80 flex items-center justify-center text-rose-600 mb-5 shadow-sm">
        <ShieldAlert className="w-9 h-9" />
      </div>

      <h1 className="text-3xl sm:text-4xl font-black text-slate-900 tracking-tight">
        403 — Access Restricted
      </h1>
      <p className="mt-3 text-sm sm:text-base text-slate-600 max-w-md font-medium leading-relaxed">
        You do not have administrative privileges to access this institutional management module.
        Please return to your authorized workspace.
      </p>

      <div className="mt-8 flex flex-col sm:flex-row items-center gap-3 w-full max-w-sm justify-center">
        <Link
          to={user ? dashboardPath : '/login'}
          className="btn-interactive w-full sm:w-auto inline-flex items-center justify-center gap-2.5 px-5 py-3 rounded-xl text-sm font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-all shadow-md shadow-slate-900/10 cursor-pointer"
        >
          <ArrowLeft className="w-5 h-5" />
          <span>{user ? 'Return to My Dashboard' : 'Sign In with Authorized Account'}</span>
        </Link>
        <Link
          to="/"
          className="btn-interactive w-full sm:w-auto inline-flex items-center justify-center gap-2.5 px-5 py-3 rounded-xl text-sm font-semibold text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 hover:border-slate-400 transition-all shadow-xs cursor-pointer"
        >
          <Home className="w-5 h-5 text-slate-500" />
          <span>System Home</span>
        </Link>
      </div>
    </div>
  )
}
