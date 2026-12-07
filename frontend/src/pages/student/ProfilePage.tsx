import { useState, useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import * as z from 'zod'
import {
  User,
  Mail,
  Building2,
  Calendar,
  Save,
  CheckCircle2,
  AlertCircle,
  Loader2,
} from 'lucide-react'
import { studentService } from '../../api/studentService'

const profileSchema = z.object({
  full_name: z.string().min(2, 'Name must be at least 2 characters'),
  email: z.string().email('Invalid email address'),
  gender: z.string().min(1, 'Gender is required'),
  department: z.string().min(2, 'Department is required'),
  batch: z.string().min(4, 'Batch year is required'),
  roll_number: z.string().min(2, 'Roll number is required'),
  phone: z.string().optional(),
  address: z.string().optional(),
})

type ProfileFormValues = z.infer<typeof profileSchema>

export default function ProfilePage() {
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [saveSuccess, setSaveSuccess] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<ProfileFormValues>({
    resolver: zodResolver(profileSchema),
    defaultValues: {
      full_name: '',
      email: '',
      gender: 'Male',
      department: 'Computer Science & Engineering',
      batch: '2023 - 2027',
      roll_number: '',
      phone: '',
      address: '',
    },
  })

  useEffect(() => {
    async function loadProfile() {
      try {
        const data = await studentService.getProfile()
        reset({
          full_name: data.full_name || '',
          email: data.email || '',
          gender: data.gender || 'Male',
          department: data.department || 'Computer Science & Engineering',
          batch: data.batch || '2023 - 2027',
          roll_number: data.roll_number || '',
          phone: data.phone || '',
          address: data.address || '',
        })
      } catch {
        setErrorMessage('Failed to load profile from server.')
      } finally {
        setIsLoading(false)
      }
    }
    loadProfile()
  }, [reset])

  const onSubmit = async (values: ProfileFormValues) => {
    setIsSubmitting(true)
    setSaveSuccess(false)
    setErrorMessage(null)

    try {
      await studentService.updateProfile({
        full_name: values.full_name,
        gender: values.gender,
        department: values.department,
        batch: values.batch,
        roll_number: values.roll_number,
        phone: values.phone,
        address: values.address,
      })
      setSaveSuccess(true)
      setTimeout(() => setSaveSuccess(false), 4000)
    } catch (err: any) {
      setErrorMessage(err.response?.data?.detail || 'Failed to update profile.')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
            Personal & Academic Profile
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Maintain your student credentials for verification by campus recruitment teams.
          </p>
        </div>
      </div>

      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs">
        {saveSuccess && (
          <div className="mb-6 p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>Profile information saved and synchronized with database successfully.</span>
          </div>
        )}

        {errorMessage && (
          <div className="mb-6 p-3 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-800 flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
            <span>{errorMessage}</span>
          </div>
        )}

        {isLoading ? (
          <div className="p-12 text-center flex flex-col items-center justify-center">
            <Loader2 className="w-6 h-6 animate-spin text-slate-600 mb-2" />
            <span className="text-xs text-slate-500">Loading student dossier...</span>
          </div>
        ) : (
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-6" noValidate>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label htmlFor="full_name" className="block text-xs font-semibold text-slate-700 mb-1">
                  Full Candidate Name
                </label>
                <div className="relative">
                  <input
                    id="full_name"
                    type="text"
                    {...register('full_name')}
                    className="w-full pl-9 pr-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900"
                  />
                  <User className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
                </div>
                {errors.full_name && (
                  <p className="mt-1 text-xs text-rose-600">{errors.full_name.message}</p>
                )}
              </div>

              <div>
                <label htmlFor="email" className="block text-xs font-semibold text-slate-700 mb-1">
                  Institutional Email Address
                </label>
                <div className="relative">
                  <input
                    id="email"
                    type="email"
                    disabled
                    {...register('email')}
                    className="w-full pl-9 pr-3.5 py-2.5 rounded-lg border border-slate-200 text-xs text-slate-500 bg-slate-50 cursor-not-allowed"
                  />
                  <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
                </div>
                <span className="text-[10px] text-slate-400 mt-1 block">Account primary identifier (read-only)</span>
              </div>

              <div>
                <label htmlFor="roll_number" className="block text-xs font-semibold text-slate-700 mb-1">
                  University Roll / Matriculation Number
                </label>
                <input
                  id="roll_number"
                  type="text"
                  {...register('roll_number')}
                  className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900"
                />
                {errors.roll_number && (
                  <p className="mt-1 text-xs text-rose-600">{errors.roll_number.message}</p>
                )}
              </div>

              <div>
                <label htmlFor="gender" className="block text-xs font-semibold text-slate-700 mb-1">
                  Gender
                </label>
                <select
                  id="gender"
                  {...register('gender')}
                  className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white focus:outline-none focus:ring-2 focus:ring-slate-900"
                >
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                  <option value="Other">Other</option>
                </select>
              </div>

              <div>
                <label htmlFor="department" className="block text-xs font-semibold text-slate-700 mb-1">
                  Academic Department
                </label>
                <div className="relative">
                  <input
                    id="department"
                    type="text"
                    {...register('department')}
                    className="w-full pl-9 pr-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900"
                  />
                  <Building2 className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
                </div>
                {errors.department && (
                  <p className="mt-1 text-xs text-rose-600">{errors.department.message}</p>
                )}
              </div>

              <div>
                <label htmlFor="batch" className="block text-xs font-semibold text-slate-700 mb-1">
                  Graduating Batch Cohort
                </label>
                <div className="relative">
                  <input
                    id="batch"
                    type="text"
                    {...register('batch')}
                    className="w-full pl-9 pr-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900"
                  />
                  <Calendar className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
                </div>
                {errors.batch && (
                  <p className="mt-1 text-xs text-rose-600">{errors.batch.message}</p>
                )}
              </div>
            </div>

            <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
              <span className="text-xs text-slate-500">
                Data secured with SQLite ORM and verified by server-side authorization
              </span>
              <button
                type="submit"
                disabled={isSubmitting}
                className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-all duration-180 ease-out shadow-xs hover:shadow-md hover:-translate-y-0.5 active:translate-y-0 active:scale-[0.98] disabled:opacity-50 disabled:pointer-events-none focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none group"
              >
                {isSubmitting ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    Saving Changes...
                  </>
                ) : (
                  <>
                    <Save className="w-4 h-4 text-slate-300 group-hover:scale-110 transition-transform duration-180" />
                    Save Profile Changes
                  </>
                )}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  )
}
