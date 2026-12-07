import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import * as z from 'zod'
import {
  Eye,
  EyeOff,
  AlertCircle,
  Loader2,
  ShieldCheck,
  UserCheck,
  Lock,
  Mail,
  Sparkles,
} from 'lucide-react'
import { useAuth } from '../../store/authStore'
import { authService, DEMO_STUDENT, DEMO_ADMIN } from '../../api/authService'
import { BrandLogo } from '../../components/common/BrandLogo'

const loginSchema = z.object({
  email: z.string().min(1, 'Email address is required').email('Enter a valid email address'),
  password: z.string().min(6, 'Password must be at least 6 characters'),
  role: z.enum(['student', 'admin']),
})

type LoginFormValues = z.infer<typeof loginSchema>

export default function LoginPage() {
  const navigate = useNavigate()
  const { login } = useAuth()
  const [showPassword, setShowPassword] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: 'student.demo@university.edu',
      password: 'password123',
      role: 'student',
    },
  })

  const currentRole = watch('role')

  const onSubmit = async (values: LoginFormValues) => {
    setIsSubmitting(true)
    setErrorMessage(null)

    try {
      const response = await authService.login({
        email: values.email,
        password: values.password,
      })

      const user = response.user
      login(response.access_token, user)

      if (user.role === 'admin') {
        navigate('/admin/dashboard')
      } else {
        navigate('/student/dashboard')
      }
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Invalid email or password.'
      setErrorMessage(typeof msg === 'string' ? msg : 'Authentication failed.')
    } finally {
      setIsSubmitting(false)
    }
  }

  const setDemoRole = (role: 'student' | 'admin') => {
    setValue('role', role)
    if (role === 'admin') {
      setValue('email', DEMO_ADMIN.email)
      setValue('password', 'AdminPass@2026')
    } else {
      setValue('email', DEMO_STUDENT.email)
      setValue('password', 'password123')
    }
  }

  return (
    <div className="min-h-screen bg-slate-50/70 flex flex-col justify-center py-12 sm:px-6 lg:px-8 font-sans antialiased selection:bg-blue-100 selection:text-blue-900">
      <div className="sm:mx-auto sm:w-full sm:max-w-md text-center">
        <Link
          to="/"
          className="inline-flex justify-center mb-4 outline-none focus-visible:ring-2 focus-visible:ring-slate-900 rounded-2xl p-1"
        >
          <BrandLogo size="lg" showTagline={false} />
        </Link>
        <h1 className="text-2xl sm:text-3xl font-black tracking-tight text-slate-900">
          Sign In to CareerPath
        </h1>
        <p className="mt-1 text-xs text-slate-500 max-w-xs mx-auto">
          Institutional Placement Assessment &amp; Analytics Portal
        </p>
      </div>

      <div className="mt-6 sm:mx-auto sm:w-full sm:max-w-md px-4 sm:px-0">
        <div className="bg-white py-8 px-6 shadow-sm border border-slate-200/90 rounded-3xl sm:px-10">
          {/* Active System Mode Pill */}
          <div className="mb-6 p-3 rounded-2xl bg-slate-50 border border-slate-200/80 flex items-center justify-between text-xs">
            <span className="font-bold text-slate-700 flex items-center gap-1.5">
              <Sparkles className="w-4 h-4 text-blue-600" />
              Portal Access Mode
            </span>
            <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-blue-100 text-blue-800">
              Live Backend
            </span>
          </div>

          {/* Role Selection Tabs with Larger Icons */}
          <div className="flex rounded-xl bg-slate-100/90 p-1 mb-6 border border-slate-200/90">
            <button
              type="button"
              onClick={() => setDemoRole('student')}
              className={`flex-1 py-2.5 text-xs font-bold rounded-lg flex items-center justify-center gap-2 transition-all duration-180 active:scale-[0.98] ${
                currentRole === 'student'
                  ? 'bg-white text-slate-900 shadow-xs ring-1 ring-slate-200/70'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/50'
              }`}
            >
              <UserCheck className="w-4.5 h-4.5 text-blue-600" strokeWidth={1.85} />
              Student Portal
            </button>
            <button
              type="button"
              onClick={() => setDemoRole('admin')}
              className={`flex-1 py-2.5 text-xs font-bold rounded-lg flex items-center justify-center gap-2 transition-all duration-180 active:scale-[0.98] ${
                currentRole === 'admin'
                  ? 'bg-white text-slate-900 shadow-xs ring-1 ring-slate-200/70'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/50'
              }`}
            >
              <ShieldCheck className="w-4.5 h-4.5 text-indigo-600" strokeWidth={1.85} />
              TPO Admin
            </button>
          </div>

          {errorMessage && (
            <div className="mb-5 p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-800 flex items-center gap-2.5">
              <AlertCircle className="w-5 h-5 text-rose-600 shrink-0" />
              <span>{errorMessage}</span>
            </div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
            <div>
              <label htmlFor="email" className="block text-xs font-bold text-slate-700 mb-1.5">
                Institutional Email Address
              </label>
              <div className="relative">
                <input
                  id="email"
                  type="email"
                  autoComplete="email"
                  {...register('email')}
                  className={`w-full pl-10 pr-3.5 py-2.5 rounded-xl border text-xs text-slate-900 bg-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900 focus:border-slate-900 transition-colors ${
                    errors.email ? 'border-rose-300 bg-rose-50/20' : 'border-slate-300'
                  }`}
                  placeholder="name@university.edu"
                />
                <Mail className="w-5 h-5 text-slate-400 absolute left-3 top-2.5 pointer-events-none" strokeWidth={1.85} />
              </div>
              {errors.email && (
                <p className="mt-1 text-xs text-rose-600 font-medium">{errors.email.message}</p>
              )}
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label htmlFor="password" className="block text-xs font-bold text-slate-700">
                  Password
                </label>
                <span className="text-[11px] text-slate-400">
                  Min 6 characters
                </span>
              </div>
              <div className="relative">
                <input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="current-password"
                  {...register('password')}
                  className={`w-full pl-10 pr-10 py-2.5 rounded-xl border text-xs text-slate-900 bg-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900 focus:border-slate-900 transition-colors ${
                    errors.password ? 'border-rose-300 bg-rose-50/20' : 'border-slate-300'
                  }`}
                  placeholder="••••••••"
                />
                <Lock className="w-5 h-5 text-slate-400 absolute left-3 top-2.5 pointer-events-none" strokeWidth={1.85} />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute inset-y-0 right-0 pr-3 flex items-center text-slate-400 hover:text-slate-700 transition-colors"
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                >
                  {showPassword ? <EyeOff className="w-5 h-5" strokeWidth={1.85} /> : <Eye className="w-5 h-5" strokeWidth={1.85} />}
                </button>
              </div>
              {errors.password && (
                <p className="mt-1 text-xs text-rose-600 font-medium">{errors.password.message}</p>
              )}
            </div>

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full flex justify-center items-center py-2.5 px-4 rounded-xl text-xs font-bold text-white bg-slate-900 hover:bg-slate-800 transition-all duration-180 ease-out shadow-xs hover:shadow-md hover:-translate-y-0.5 active:translate-y-0 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none disabled:opacity-50 disabled:pointer-events-none mt-2"
            >
              {isSubmitting ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin mr-2" />
                  Verifying Credentials...
                </>
              ) : (
                `Enter ${currentRole === 'admin' ? 'TPO Portal' : 'Student Workspace'}`
              )}
            </button>
          </form>

          {/* Quick Demo Pre-fill Links */}
          <div className="mt-6 pt-5 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
            <span className="font-semibold text-slate-600">Quick Autofill:</span>
            <div className="space-x-3">
              <button
                type="button"
                onClick={() => setDemoRole('student')}
                className="text-blue-600 hover:text-blue-800 font-bold transition-colors"
              >
                Student Demo
              </button>
              <span className="text-slate-300">•</span>
              <button
                type="button"
                onClick={() => setDemoRole('admin')}
                className="text-indigo-600 hover:text-indigo-800 font-bold transition-colors"
              >
                Admin Demo
              </button>
            </div>
          </div>

          <div className="mt-5 text-center pt-3 border-t border-slate-100/80">
            <p className="text-xs text-slate-500">
              New candidate?{' '}
              <Link to="/register" className="font-bold text-slate-900 hover:text-blue-700 underline underline-offset-2">
                Register student profile
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

