import { useState, useEffect } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import * as z from 'zod'
import {
  GraduationCap,
  Save,
  CheckCircle2,
  AlertCircle,
  Loader2,
} from 'lucide-react'
import { StatCard } from '../../components/common/StatCard'
import { studentService } from '../../api/studentService'

const academicsSchema = z.object({
  ssc_percentage: z.number().min(0, 'Min 0%').max(100, 'Max 100%'),
  ssc_board: z.string().min(2, 'Board name is required'),
  hsc_percentage: z.number().min(0, 'Min 0%').max(100, 'Max 100%'),
  hsc_board: z.string().min(2, 'Board name is required'),
  hsc_stream: z.string().min(2, 'Stream is required'),
  degree_percentage: z.number().min(0, 'Min 0%').max(100, 'Max 100%'),
  degree_type: z.string().min(2, 'Degree type is required'),
  current_cgpa: z.number().min(0, 'Min 0.0').max(10, 'Max 10.0'),
  active_backlogs: z.number().min(0, 'Min 0').max(20, 'Max 20'),
  history_backlogs: z.number().min(0, 'Min 0').max(30, 'Max 30'),
  aptitude_score: z.number().min(0, 'Min 0').max(100, 'Max 100'),
  communication_rating: z.number().min(0, 'Min 0.0').max(10, 'Max 10.0'),
})

type AcademicsFormValues = z.infer<typeof academicsSchema>

export default function AcademicsPage() {
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [saveSuccess, setSaveSuccess] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  const {
    register,
    handleSubmit,
    watch,
    reset,
    formState: { errors },
  } = useForm<AcademicsFormValues>({
    resolver: zodResolver(academicsSchema),
    defaultValues: {
      ssc_percentage: 85.0,
      ssc_board: 'Central (CBSE)',
      hsc_percentage: 82.5,
      hsc_board: 'Central (CBSE)',
      hsc_stream: 'Science (PCM)',
      degree_percentage: 78.5,
      degree_type: 'B.Tech - Computer Science',
      current_cgpa: 8.4,
      active_backlogs: 0,
      history_backlogs: 0,
      aptitude_score: 80,
      communication_rating: 8.0,
    },
  })

  const currentCgpa = watch('current_cgpa')
  const activeBacklogs = watch('active_backlogs')

  useEffect(() => {
    async function loadAcademics() {
      try {
        const data = await studentService.getAcademics()
        reset({
          ssc_percentage: data.ssc_percentage || 85.0,
          ssc_board: data.ssc_board || 'Central (CBSE)',
          hsc_percentage: data.hsc_percentage || 82.5,
          hsc_board: data.hsc_board || 'Central (CBSE)',
          hsc_stream: data.hsc_stream || 'Science (PCM)',
          degree_percentage: data.degree_percentage || 78.5,
          degree_type: data.degree_type || 'B.Tech - Computer Science',
          current_cgpa: data.current_cgpa || 8.4,
          active_backlogs: data.active_backlogs || 0,
          history_backlogs: data.history_backlogs || 0,
          aptitude_score: data.aptitude_score || 80,
          communication_rating: data.communication_rating || 8.0,
        })
      } catch {
        setErrorMessage('Failed to load academic records.')
      } finally {
        setIsLoading(false)
      }
    }
    loadAcademics()
  }, [reset])

  const onSubmit = async (values: AcademicsFormValues) => {
    setIsSubmitting(true)
    setSaveSuccess(false)
    setErrorMessage(null)

    try {
      await studentService.updateAcademics(values)
      setSaveSuccess(true)
      setTimeout(() => setSaveSuccess(false), 4000)
    } catch (err: any) {
      setErrorMessage(err.response?.data?.detail || 'Failed to update academic record.')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
            Academic Performance & Scores
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Official secondary, higher secondary, undergraduate, and evaluation scores.
          </p>
        </div>
      </div>

      {/* Snapshot Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard
          title="Current CGPA"
          value={currentCgpa ? `${currentCgpa.toFixed(2)} / 10` : 'N/A'}
          subtitle="Cumulative grade point average"
          icon={GraduationCap}
          badge={currentCgpa >= 8.0 ? 'Distinction' : 'Standard'}
        />
        <StatCard
          title="Active Backlogs"
          value={activeBacklogs !== undefined ? String(activeBacklogs) : '0'}
          subtitle="Zero standing deficit preferred"
          icon={CheckCircle2}
          badge={activeBacklogs === 0 ? 'Clear Track' : 'Needs Resolution'}
        />
        <StatCard
          title="Undergraduate Aggregate"
          value={`${watch('degree_percentage') || 0}%`}
          subtitle="Key ML model feature metric"
          icon={GraduationCap}
          badge="Degree Mark"
        />
      </div>

      <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs">
        {saveSuccess && (
          <div className="mb-6 p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>Academic record successfully persisted to database.</span>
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
            <span className="text-xs text-slate-500">Loading academic metrics...</span>
          </div>
        ) : (
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-6" noValidate>
            <div className="border-b border-slate-100 pb-5">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-4">
                Secondary & Higher Secondary Foundations
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div>
                  <label htmlFor="ssc_percentage" className="block text-xs font-semibold text-slate-700 mb-1">
                    10th / Secondary Percentage (%)
                  </label>
                  <input
                    id="ssc_percentage"
                    type="number"
                    step="0.01"
                    {...register('ssc_percentage', { valueAsNumber: true })}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                  {errors.ssc_percentage && (
                    <p className="mt-1 text-xs text-rose-600">{errors.ssc_percentage.message}</p>
                  )}
                </div>

                <div>
                  <label htmlFor="ssc_board" className="block text-xs font-semibold text-slate-700 mb-1">
                    10th Board Type
                  </label>
                  <input
                    id="ssc_board"
                    type="text"
                    {...register('ssc_board')}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                  {errors.ssc_board && (
                    <p className="mt-1 text-xs text-rose-600">{errors.ssc_board.message}</p>
                  )}
                </div>

                <div>
                  <label htmlFor="hsc_percentage" className="block text-xs font-semibold text-slate-700 mb-1">
                    12th / Higher Secondary (%)
                  </label>
                  <input
                    id="hsc_percentage"
                    type="number"
                    step="0.01"
                    {...register('hsc_percentage', { valueAsNumber: true })}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                  {errors.hsc_percentage && (
                    <p className="mt-1 text-xs text-rose-600">{errors.hsc_percentage.message}</p>
                  )}
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-4">
                <div>
                  <label htmlFor="hsc_board" className="block text-xs font-semibold text-slate-700 mb-1">
                    12th Board Type
                  </label>
                  <input
                    id="hsc_board"
                    type="text"
                    {...register('hsc_board')}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                  {errors.hsc_board && (
                    <p className="mt-1 text-xs text-rose-600">{errors.hsc_board.message}</p>
                  )}
                </div>

                <div>
                  <label htmlFor="hsc_stream" className="block text-xs font-semibold text-slate-700 mb-1">
                    12th Specialization Stream
                  </label>
                  <input
                    id="hsc_stream"
                    type="text"
                    {...register('hsc_stream')}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                  {errors.hsc_stream && (
                    <p className="mt-1 text-xs text-rose-600">{errors.hsc_stream.message}</p>
                  )}
                </div>
              </div>
            </div>

            <div className="border-b border-slate-100 pb-5">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-4">
                Degree Academic & Evaluation Metrics
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
                <div>
                  <label htmlFor="degree_percentage" className="block text-xs font-semibold text-slate-700 mb-1">
                    Degree Aggregate (%)
                  </label>
                  <input
                    id="degree_percentage"
                    type="number"
                    step="0.01"
                    {...register('degree_percentage', { valueAsNumber: true })}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                </div>

                <div>
                  <label htmlFor="degree_type" className="block text-xs font-semibold text-slate-700 mb-1">
                    Degree Program
                  </label>
                  <input
                    id="degree_type"
                    type="text"
                    {...register('degree_type')}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                </div>

                <div>
                  <label htmlFor="current_cgpa" className="block text-xs font-semibold text-slate-700 mb-1">
                    Current CGPA (0.0–10.0)
                  </label>
                  <input
                    id="current_cgpa"
                    type="number"
                    step="0.01"
                    {...register('current_cgpa', { valueAsNumber: true })}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                </div>

                <div>
                  <label htmlFor="active_backlogs" className="block text-xs font-semibold text-slate-700 mb-1">
                    Active (Standing) Backlogs
                  </label>
                  <input
                    id="active_backlogs"
                    type="number"
                    {...register('active_backlogs', { valueAsNumber: true })}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-4">
                <div>
                  <label htmlFor="history_backlogs" className="block text-xs font-semibold text-slate-700 mb-1">
                    Historical Total Backlogs
                  </label>
                  <input
                    id="history_backlogs"
                    type="number"
                    {...register('history_backlogs', { valueAsNumber: true })}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                </div>

                <div>
                  <label htmlFor="aptitude_score" className="block text-xs font-semibold text-slate-700 mb-1">
                    Employability / Aptitude Score (%)
                  </label>
                  <input
                    id="aptitude_score"
                    type="number"
                    step="0.01"
                    {...register('aptitude_score', { valueAsNumber: true })}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                </div>

                <div>
                  <label htmlFor="communication_rating" className="block text-xs font-semibold text-slate-700 mb-1">
                    Communication Rating (1.0–10.0)
                  </label>
                  <input
                    id="communication_rating"
                    type="number"
                    step="0.1"
                    {...register('communication_rating', { valueAsNumber: true })}
                    className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                  />
                </div>
              </div>
            </div>

            <div className="pt-4 flex items-center justify-between">
              <span className="text-xs text-slate-500">
                Academic attributes are securely synchronized with the backend ML data model
              </span>
              <button
                type="submit"
                disabled={isSubmitting}
                className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-all duration-180 ease-out shadow-xs hover:shadow-md hover:-translate-y-0.5 active:translate-y-0 active:scale-[0.98] disabled:opacity-50 disabled:pointer-events-none focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none group"
              >
                {isSubmitting ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    Updating Academic Dossier...
                  </>
                ) : (
                  <>
                    <Save className="w-4 h-4 text-slate-300 group-hover:scale-110 transition-transform duration-180" />
                    Save Academic Records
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
