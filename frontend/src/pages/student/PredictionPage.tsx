import React, { useState, useEffect, useMemo } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import * as z from 'zod'
import {
  Sparkles,
  Brain,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Loader2,
  Cpu,
  Lightbulb,
  Info,
  ShieldCheck,
} from 'lucide-react'
import { predictionService, type PredictionPayload } from '../../api/predictionService'
import { studentService } from '../../api/studentService'
import type { PredictionResult } from '../../types'
import { FeaturePerformanceCard } from '../../components/prediction/FeaturePerformanceCard'
import { ShapAttributionCard } from '../../components/prediction/ShapAttributionCard'
import { deriveClientFeatureScores } from '../../lib/scoring'

const predictionSchema = z.object({
  gender: z.string().min(1, 'Gender is required'),
  ssc_p: z.number().min(0, 'Min 0%').max(100, 'Max 100%'),
  ssc_b: z.string().min(1, '10th Board is required'),
  hsc_p: z.number().min(0, 'Min 0%').max(100, 'Max 100%'),
  hsc_b: z.string().min(1, '12th Board is required'),
  hsc_s: z.string().min(1, '12th Stream is required'),
  degree_p: z.number().min(0, 'Min 0%').max(100, 'Max 100%'),
  degree_t: z.string().min(1, 'Degree field is required'),
  workex: z.string().min(1, 'Work experience status is required'),
  etest_p: z.number().min(0, 'Min 0%').max(100, 'Max 100%'),
  specialisation: z.string().min(1, 'Specialisation is required'),
  mba_p: z.number().min(0, 'Min 0%').max(100, 'Max 100%'),
  cgpa: z.number().optional(),
})

type PredictionFormValues = z.infer<typeof predictionSchema>

export default function PredictionPage() {
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [predictionResult, setPredictionResult] = useState<PredictionResult | null>(null)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [isLoadingProfile, setIsLoadingProfile] = useState(true)

  const [lastSubmittedValues, setLastSubmittedValues] = useState<Record<string, any>>({})

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<PredictionFormValues>({
    resolver: zodResolver(predictionSchema),
    defaultValues: {
      gender: 'M',
      ssc_p: 75.0,
      ssc_b: 'Central',
      hsc_p: 72.5,
      hsc_b: 'Central',
      hsc_s: 'Commerce',
      degree_p: 70.0,
      degree_t: 'Sci&Tech',
      workex: 'Yes',
      etest_p: 78.0,
      specialisation: 'Mkt&Fin',
      mba_p: 68.0,
      cgpa: 8.2,
    },
  })

  // Pre-fill form from student profile if available
  useEffect(() => {
    async function loadStudentData() {
      try {
        const [profile, academics] = await Promise.allSettled([
          studentService.getProfile(),
          studentService.getAcademics(),
        ])

        const prof = profile.status === 'fulfilled' ? profile.value : null
        const acad = academics.status === 'fulfilled' ? academics.value : null

        if (prof || acad) {
          reset({
            gender: prof?.gender === 'Female' ? 'F' : 'M',
            ssc_p: acad?.ssc_percentage || prof?.ssc_percentage || 75.0,
            ssc_b: acad?.ssc_board && acad.ssc_board.toLowerCase().includes('others') ? 'Others' : 'Central',
            hsc_p: acad?.hsc_percentage || prof?.hsc_percentage || 72.5,
            hsc_b: acad?.hsc_board && acad.hsc_board.toLowerCase().includes('others') ? 'Others' : 'Central',
            hsc_s: acad?.hsc_stream || 'Commerce',
            degree_p: acad?.degree_percentage || prof?.degree_percentage || 70.0,
            degree_t: acad?.degree_type?.includes('Tech') ? 'Sci&Tech' : 'Comm&Mgmt',
            workex: prof?.work_experience ? 'Yes' : 'No',
            etest_p: acad?.aptitude_score || prof?.etest_percentage || 78.0,
            specialisation: 'Mkt&Fin',
            mba_p: prof?.communication_score ? prof.communication_score * 10 : 68.0,
            cgpa: prof?.cgpa || acad?.current_cgpa || 8.2,
          })
        }
      } catch {
        // Fallback to default values
      } finally {
        setIsLoadingProfile(false)
      }
    }
    loadStudentData()
  }, [reset])

  const onSubmit = async (values: PredictionFormValues) => {
    setIsSubmitting(true)
    setErrorMessage(null)

    const payload: PredictionPayload = {
      gender: values.gender,
      ssc_p: Number(values.ssc_p),
      ssc_b: values.ssc_b,
      hsc_p: Number(values.hsc_p),
      hsc_b: values.hsc_b,
      hsc_s: values.hsc_s,
      degree_p: Number(values.degree_p),
      degree_t: values.degree_t,
      workex: values.workex,
      etest_p: Number(values.etest_p),
      specialisation: values.specialisation,
      mba_p: Number(values.mba_p),
      cgpa: values.cgpa,
    }

    try {
      setLastSubmittedValues({
        ...payload,
        communication_score: values.mba_p,
      })
      const result = await predictionService.submitPrediction(payload)
      setPredictionResult(result)
    } catch (err: any) {
      const msg = err.response?.data?.detail || err.message || 'Prediction execution failed. Please verify your inputs.'
      setErrorMessage(typeof msg === 'string' ? msg : JSON.stringify(msg))
    } finally {
      setIsSubmitting(false)
    }
  }

  const isPlaced = predictionResult?.predicted_outcome === 'Placed'
  const probabilityPercent = predictionResult
    ? Math.round(predictionResult.placement_probability * 1000) / 10
    : 0
  const thresholdPercent = predictionResult
    ? Math.round(predictionResult.decision_threshold * 100)
    : 60

  const derivedScores = useMemo(() => {
    if (!predictionResult) return []
    if (predictionResult.feature_scores && predictionResult.feature_scores.length > 0) {
      return predictionResult.feature_scores
    }
    return deriveClientFeatureScores(lastSubmittedValues)
  }, [predictionResult, lastSubmittedValues])

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
            Placement Probability & Explainability Engine
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-blue-100 text-blue-800 border border-blue-200">
              SHAP Enabled
            </span>
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Submit academic profile vectors to receive calibrated placement predictions, SHAP attribution, and targeted growth areas.
          </p>
        </div>
      </div>

      {/* Advisory Notice */}
      <div className="p-4 rounded-xl bg-blue-50/70 border border-blue-200/80 flex items-start gap-3">
        <Info className="w-5 h-5 text-blue-600 shrink-0 mt-0.5" />
        <div className="text-xs text-blue-900 leading-relaxed">
          <strong>Empirical Cohort Modeling Notice:</strong> Probability estimates and feature attributions are computed from historical placement benchmarks using a cross-validated Support Vector Classifier. Estimates reflect historical patterns and developmental priorities; they do not constitute a legal or contractual employment guarantee.
        </div>
      </div>

      {errorMessage && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 flex items-center gap-3 text-xs font-medium">
          <AlertTriangle className="w-5 h-5 text-rose-600 shrink-0" />
          <span>{errorMessage}</span>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Form Column (7 Cols) */}
        <div className="lg:col-span-6 bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs">
          <div className="flex items-center justify-between pb-4 border-b border-slate-100 mb-5">
            <div className="flex items-center gap-2">
              <Cpu className="w-5 h-5 text-slate-700" />
              <h2 className="text-sm font-bold text-slate-900">Student Feature Vector</h2>
            </div>
            <span className="text-[11px] text-slate-400">
              {isLoadingProfile ? 'Loading Profile...' : 'Auto-populated from Dossier'}
            </span>
          </div>

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label htmlFor="gender" className="block text-xs font-semibold text-slate-700 mb-1">
                  Gender
                </label>
                <select
                  id="gender"
                  {...register('gender')}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                >
                  <option value="M">Male</option>
                  <option value="F">Female</option>
                </select>
              </div>

              <div>
                <label htmlFor="workex" className="block text-xs font-semibold text-slate-700 mb-1">
                  Prior Work Experience / Internships
                </label>
                <select
                  id="workex"
                  {...register('workex')}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                >
                  <option value="Yes">Yes — Completed Experience</option>
                  <option value="No">No — None Reported</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label htmlFor="ssc_p" className="block text-xs font-semibold text-slate-700 mb-1">
                  10th Secondary Percentage (%)
                </label>
                <input
                  id="ssc_p"
                  type="number"
                  step="0.1"
                  {...register('ssc_p', { valueAsNumber: true })}
                  className="w-full px-3.5 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                />
                {errors.ssc_p && <p className="mt-1 text-xs text-rose-600">{errors.ssc_p.message}</p>}
              </div>

              <div>
                <label htmlFor="ssc_b" className="block text-xs font-semibold text-slate-700 mb-1">
                  10th Board Type
                </label>
                <select
                  id="ssc_b"
                  {...register('ssc_b')}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                >
                  <option value="Central">Central (CBSE/ICSE)</option>
                  <option value="Others">State Board / Others</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <label htmlFor="hsc_p" className="block text-xs font-semibold text-slate-700 mb-1">
                  12th HSC (%)
                </label>
                <input
                  id="hsc_p"
                  type="number"
                  step="0.1"
                  {...register('hsc_p', { valueAsNumber: true })}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                />
                {errors.hsc_p && <p className="mt-1 text-xs text-rose-600">{errors.hsc_p.message}</p>}
              </div>

              <div>
                <label htmlFor="hsc_b" className="block text-xs font-semibold text-slate-700 mb-1">
                  12th Board
                </label>
                <select
                  id="hsc_b"
                  {...register('hsc_b')}
                  className="w-full px-2.5 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                >
                  <option value="Central">Central</option>
                  <option value="Others">Others</option>
                </select>
              </div>

              <div>
                <label htmlFor="hsc_s" className="block text-xs font-semibold text-slate-700 mb-1">
                  12th Stream
                </label>
                <select
                  id="hsc_s"
                  {...register('hsc_s')}
                  className="w-full px-2.5 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                >
                  <option value="Commerce">Commerce</option>
                  <option value="Science">Science</option>
                  <option value="Arts">Arts</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label htmlFor="degree_p" className="block text-xs font-semibold text-slate-700 mb-1">
                  Undergraduate Degree Agg (%)
                </label>
                <input
                  id="degree_p"
                  type="number"
                  step="0.1"
                  {...register('degree_p', { valueAsNumber: true })}
                  className="w-full px-3.5 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                />
                {errors.degree_p && <p className="mt-1 text-xs text-rose-600">{errors.degree_p.message}</p>}
              </div>

              <div>
                <label htmlFor="degree_t" className="block text-xs font-semibold text-slate-700 mb-1">
                  Degree Field
                </label>
                <select
                  id="degree_t"
                  {...register('degree_t')}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                >
                  <option value="Sci&Tech">Science & Technology (B.Tech / B.Sc)</option>
                  <option value="Comm&Mgmt">Commerce & Management (B.Com / BBA)</option>
                  <option value="Others">Other Discipline</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <label htmlFor="etest_p" className="block text-xs font-semibold text-slate-700 mb-1">
                  Employability Test (%)
                </label>
                <input
                  id="etest_p"
                  type="number"
                  step="0.1"
                  {...register('etest_p', { valueAsNumber: true })}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                />
                {errors.etest_p && <p className="mt-1 text-xs text-rose-600">{errors.etest_p.message}</p>}
              </div>

              <div>
                <label htmlFor="specialisation" className="block text-xs font-semibold text-slate-700 mb-1">
                  Specialisation
                </label>
                <select
                  id="specialisation"
                  {...register('specialisation')}
                  className="w-full px-2.5 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                >
                  <option value="Mkt&Fin">Marketing & Finance</option>
                  <option value="Mkt&HR">Marketing & HR</option>
                </select>
              </div>

              <div>
                <label htmlFor="mba_p" className="block text-xs font-semibold text-slate-700 mb-1">
                  Communication (%)
                </label>
                <input
                  id="mba_p"
                  type="number"
                  step="0.1"
                  {...register('mba_p', { valueAsNumber: true })}
                  className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                />
                {errors.mba_p && <p className="mt-1 text-xs text-rose-600">{errors.mba_p.message}</p>}
              </div>
            </div>

            <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
              <span className="text-[11px] text-slate-500">
                Validated server-side with calibrated decision threshold
              </span>
              <button
                type="submit"
                disabled={isSubmitting}
                className="btn-interactive inline-flex items-center gap-2.5 px-6 py-3 rounded-xl text-xs sm:text-sm font-semibold text-white bg-slate-900 hover:bg-slate-800 shadow-md shadow-slate-900/10 disabled:opacity-50 disabled:pointer-events-none group cursor-pointer"
              >
                {isSubmitting ? (
                  <>
                    <Loader2 className="w-4.5 h-4.5 animate-spin" />
                    <span>Executing Model Inference...</span>
                  </>
                ) : (
                  <>
                    <Sparkles className="w-4.5 h-4.5 text-blue-300 group-hover:scale-115 transition-transform duration-180" />
                    <span>Calculate Placement Odds</span>
                  </>
                )}
              </button>
            </div>
          </form>
        </div>

        {/* Prediction & SHAP Results Column (6 Cols) */}
        <div className="lg:col-span-6 space-y-6">
          {predictionResult ? (
            <>
              {/* Primary Prediction Result Card */}
              <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs">
                <div className="flex items-center justify-between pb-4 border-b border-slate-100 mb-4">
                  <div className="flex items-center gap-2">
                    <Brain className="w-5 h-5 text-slate-700" />
                    <h2 className="text-sm font-bold text-slate-900">Inference Assessment</h2>
                  </div>
                  <span className="text-xs font-mono text-slate-500">
                    ID #{predictionResult.id}
                  </span>
                </div>

                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 rounded-xl bg-slate-50/80 border border-slate-200">
                  <div>
                    <span className="text-xs font-semibold text-slate-500 block mb-1">
                      Classification Outcome
                    </span>
                    <div className="flex items-center gap-2">
                      {isPlaced ? (
                        <>
                          <CheckCircle2 className="w-6 h-6 text-emerald-600" />
                          <span className="text-xl font-extrabold text-emerald-700">Placed</span>
                        </>
                      ) : (
                        <>
                          <XCircle className="w-6 h-6 text-rose-600" />
                          <span className="text-xl font-extrabold text-rose-700">Not Placed</span>
                        </>
                      )}
                    </div>
                  </div>

                  <div className="sm:text-right">
                    <span className="text-xs font-semibold text-slate-500 block mb-1">
                      Overall Placement Probability
                    </span>
                    <div className="text-2xl font-black font-mono text-slate-900">
                      {probabilityPercent}%
                    </div>
                    <span className="text-[11px] text-slate-500">
                      Decision Threshold: &ge; {thresholdPercent}% for Placed
                    </span>
                  </div>
                </div>

                {/* Probability Bar */}
                <div className="mt-4">
                  <div className="flex items-center justify-between text-xs mb-1.5 font-medium">
                    <span className="text-slate-600">Model-Predicted Cohort Likelihood</span>
                    <span className="font-mono text-slate-900 font-bold">{probabilityPercent}%</span>
                  </div>
                  <div className="relative w-full bg-slate-100 h-3 rounded-full overflow-hidden">
                    <div
                      className={`h-3 rounded-full transition-all duration-500 ${
                        isPlaced ? 'bg-emerald-600' : 'bg-rose-500'
                      }`}
                      style={{ width: `${Math.min(100, Math.max(5, probabilityPercent))}%` }}
                    />
                  </div>
                  <div className="flex justify-between text-[10px] text-slate-400 mt-1 font-mono">
                    <span>0%</span>
                    <span>Decision Boundary: {thresholdPercent}%</span>
                    <span>100%</span>
                  </div>
                </div>

                <div className="mt-3.5 p-2.5 rounded-xl bg-slate-50 border border-slate-200/60 text-[11px] text-slate-500 flex items-start gap-2">
                  <ShieldCheck className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                  <span>
                    <strong>Statistical Context:</strong> The overall probability is derived from multi-feature ML inference. It reflects patterns learned from verified historical cohorts and does not constitute an individual future guarantee.
                  </span>
                </div>

                <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500">
                  <span>Model: <strong>{predictionResult.model_name}</strong> ({predictionResult.model_version})</span>
                  <span>SHAP Status: <strong className="text-emerald-700 uppercase">{predictionResult.explanation_status}</strong></span>
                </div>
              </div>

              {/* Section 1: Placement Readiness by Feature (0-100 Performance Bars) */}
              <FeaturePerformanceCard scores={derivedScores} />

              {/* Section 2: How These Factors Influence Your Prediction (Actual SHAP Attribution) */}
              <ShapAttributionCard
                contributions={predictionResult.shap_contributions}
                explanationStatus={predictionResult.explanation_status}
                modelName={predictionResult.model_name}
                modelVersion={predictionResult.model_version}
              />

              {/* Actionable Recommendations */}
              {predictionResult.recommendations && predictionResult.recommendations.length > 0 && (
                <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs">
                  <div className="flex items-center gap-2 pb-3 border-b border-slate-100 mb-4">
                    <Lightbulb className="w-4 h-4 text-amber-500" />
                    <h3 className="text-sm font-bold text-slate-900">
                      Personalized Action Plan
                    </h3>
                  </div>

                  <div className="space-y-3">
                    {predictionResult.recommendations.map((rec, i) => (
                      <div
                        key={i}
                        className={`p-3.5 rounded-xl border text-xs leading-relaxed ${
                          rec.priority === 'high'
                            ? 'bg-rose-50/50 border-rose-200 text-rose-900'
                            : rec.priority === 'medium'
                            ? 'bg-amber-50/50 border-amber-200 text-amber-900'
                            : 'bg-emerald-50/50 border-emerald-200 text-emerald-900'
                        }`}
                      >
                        <div className="flex items-center justify-between mb-1">
                          <span className="font-bold text-slate-900">{rec.title || rec.area}</span>
                          <span
                            className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider ${
                              rec.priority === 'high'
                                ? 'bg-rose-100 text-rose-800'
                                : rec.priority === 'medium'
                                ? 'bg-amber-100 text-amber-800'
                                : 'bg-emerald-100 text-emerald-800'
                            }`}
                          >
                            {rec.priority} Priority
                          </span>
                        </div>
                        <p className="text-slate-700">{rec.message || rec.suggestion}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          ) : (
            /* Awaiting Input Empty State */
            <div className="bg-white rounded-2xl border border-slate-200/80 p-8 shadow-xs text-center flex flex-col items-center justify-center min-h-[420px]">
              <div className="w-14 h-14 rounded-2xl bg-blue-50 border border-blue-200 flex items-center justify-center text-blue-700 mb-4 shadow-xs">
                <Brain className="w-7 h-7" />
              </div>
              <h3 className="text-base font-bold text-slate-900">
                Awaiting Feature Submission
              </h3>
              <p className="text-xs text-slate-500 mt-2 max-w-sm leading-relaxed">
                Adjust academic and skill parameters on the left and submit to trigger the trained SVM inference pipeline and receive full SHAP factor breakdowns.
              </p>
              <div className="mt-6 flex items-center gap-2 text-xs text-slate-500 bg-slate-50 px-3.5 py-2 rounded-lg border border-slate-200">
                <ShieldCheck className="w-4 h-4 text-emerald-600" />
                <span>Active Production Model: Support Vector Classifier (Threshold: 0.60)</span>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
