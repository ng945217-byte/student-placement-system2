import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import {
  GraduationCap,
  Sparkles,
  Award,
  ArrowRight,
  Brain,
  CheckCircle2,
  Clock,
  Lightbulb,
  Briefcase,
  TrendingUp,
  FileText,
  Activity,
  Layers,
} from 'lucide-react'
import { useAuth } from '../../store/authStore'
import { StatCard } from '../../components/common/StatCard'
import { StatusBadge } from '../../components/common/StatusBadge'
import { predictionService, type PredictionHistoryRecord } from '../../api/predictionService'

export default function StudentDashboardPage() {
  const { user } = useAuth()
  const [profileCompletion] = useState(85)
  const [latestPrediction, setLatestPrediction] = useState<PredictionHistoryRecord | null>(null)

  useEffect(() => {
    async function loadLatestPrediction() {
      try {
        const history = await predictionService.getHistory()
        if (history && history.length > 0) {
          setLatestPrediction(history[0])
        }
      } catch {
        // Silently keep default state if not yet available
      }
    }
    loadLatestPrediction()
  }, [])

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div className="relative overflow-hidden bg-white/95 rounded-3xl border border-slate-200/90 p-6 sm:p-8 shadow-xs card-lift">
        <div className="pointer-events-none absolute -right-12 -top-12 w-64 h-64 rounded-full bg-gradient-to-br from-blue-500/10 via-indigo-500/5 to-transparent blur-2xl" />

        <div className="relative z-10 flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-3">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-slate-100 border border-slate-200/70 text-slate-700 text-xs font-bold">
              <span className="flex h-2 w-2 relative">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-blue-600"></span>
              </span>
              <span>Academic Year 2026–2027 • Senior Placement Cycle</span>
            </div>

            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Welcome back, <span className="text-gradient">{user?.full_name || 'Student Candidate'}</span>
            </h1>

            <p className="text-xs sm:text-sm text-slate-600 max-w-2xl leading-relaxed">
              Monitor your academic records, technical projects, and evaluate your placement readiness score
              with our machine learning explanation engine.
            </p>

            {/* Quick Action Chips */}
            <div className="pt-2 flex flex-wrap items-center gap-2.5">
              <Link
                to="/student/prediction"
                className="btn-interactive inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-bold text-white bg-gradient-to-r from-slate-900 via-slate-800 to-indigo-950 hover:from-slate-800 hover:to-indigo-900 shadow-md shadow-slate-900/10 group cursor-pointer"
              >
                <Sparkles className="w-4 h-4 text-blue-300 group-hover:scale-115 transition-transform duration-180" />
                <span>Run Live Prediction</span>
              </Link>
              <Link
                to="/student/profile"
                className="btn-interactive inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-bold text-slate-700 bg-slate-100 hover:bg-slate-200/90 shadow-2xs group cursor-pointer"
              >
                <FileText className="w-4 h-4 text-slate-500 group-hover:text-slate-800 group-hover:scale-115 transition-all duration-180" />
                <span>Update Profile</span>
              </Link>
              <Link
                to="/student/skills"
                className="btn-interactive inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-bold text-slate-700 bg-slate-100 hover:bg-slate-200/90 shadow-2xs group cursor-pointer"
              >
                <Brain className="w-4 h-4 text-slate-500 group-hover:text-slate-800 group-hover:scale-115 transition-all duration-180" />
                <span>Skills Portfolio</span>
              </Link>
            </div>
          </div>

          {/* Profile Readiness Meter */}
          <div className="bg-slate-50/80 border border-slate-200/90 rounded-2xl p-5 min-w-[260px] shadow-2xs">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-bold text-slate-700">Dossier Readiness</span>
              <span className="text-sm font-extrabold text-slate-900">{profileCompletion}%</span>
            </div>
            <div className="w-full bg-slate-200/80 h-2.5 rounded-full overflow-hidden p-0.5">
              <div
                className="bg-gradient-to-r from-blue-600 to-indigo-600 h-full rounded-full transition-all duration-500 shadow-2xs"
                style={{ width: `${profileCompletion}%` }}
              />
            </div>
            <div className="mt-3 space-y-1.5 text-[11px] font-medium text-slate-500">
              <p className="flex items-center gap-1.5 text-emerald-700 font-semibold">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                Academic Transcripts Verified
              </p>
              <p className="flex items-center gap-1.5 text-slate-600">
                <Lightbulb className="w-3.5 h-3.5 text-amber-500" />
                Add 1 more project for 100% eligibility
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Metric Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Current CGPA"
          value="8.42"
          subtitle="10.0 Grade Point Scale"
          icon={GraduationCap}
          trend={{ value: '+0.18 past term', isPositive: true }}
          badge="Distinction"
          color="blue"
        />
        <StatCard
          title="Active Backlogs"
          value="0"
          subtitle="Clean record across all semesters"
          icon={CheckCircle2}
          badge="Zero Deficit"
          color="emerald"
        />
        <StatCard
          title="Verified Skills"
          value="7 Skills"
          subtitle="Programming, DB & Tools"
          icon={Brain}
          badge="Job Ready"
          color="purple"
        />
        <StatCard
          title="Internships Completed"
          value="2 Drives"
          subtitle="Full-Stack & Cloud roles"
          icon={Award}
          badge="High Impact"
          color="amber"
        />
      </div>

      {/* Two-Column Placement Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: AI Prediction Insight Card */}
        <div className="lg:col-span-2 bg-white rounded-3xl border border-slate-200/80 p-6 sm:p-7 shadow-xs card-lift">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-slate-100">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-2xl bg-gradient-to-tr from-indigo-900 to-slate-900 text-white flex items-center justify-center shadow-xs">
                <Sparkles className="w-5 h-5 text-indigo-300" />
              </div>
              <div>
                <h2 className="text-base font-bold text-slate-900">Placement Prediction Engine</h2>
                <p className="text-xs text-slate-500">FastAPI ML Pipeline • SHAP Feature Attribution</p>
              </div>
            </div>
            <Link
              to="/student/prediction"
              className="btn-interactive inline-flex items-center gap-2 text-xs font-bold text-blue-600 hover:text-blue-800 bg-blue-50/80 hover:bg-blue-100/90 px-3.5 py-2 rounded-xl transition-all duration-180 group shadow-2xs"
            >
              <span>Configure Parameters</span>
              <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform duration-180" />
            </Link>
          </div>

          <div className="py-6">
            {latestPrediction ? (
              <div className="space-y-5">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between p-4 rounded-2xl bg-slate-50 border border-slate-200/70 gap-4">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                      Evaluated Probability
                    </span>
                    <div className="text-3xl font-extrabold text-slate-900 mt-0.5">
                      {((latestPrediction.placement_probability ?? 0) * 100).toFixed(1)}%
                    </div>
                    <p className="text-xs text-slate-500 mt-1">
                      Calibrated Model: <span className="font-semibold">{latestPrediction.model_version || 'Champion SVM'}</span>
                    </p>
                  </div>
                  <div className="flex sm:flex-col items-center sm:items-end justify-between gap-2">
                    <StatusBadge status={latestPrediction.predicted_outcome || 'Placed'} />
                    <span className="text-[11px] text-slate-400">
                      {new Date(latestPrediction.created_at).toLocaleDateString()}
                    </span>
                  </div>
                </div>

                <div>
                  <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2.5">
                    Key Influencing Factors (SHAP Contributions)
                  </h3>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div className="p-3 rounded-xl bg-emerald-50/60 border border-emerald-100">
                      <div className="flex items-center gap-1.5 text-emerald-800 text-xs font-bold">
                        <TrendingUp className="w-3.5 h-3.5 text-emerald-600" />
                        Strong Academic CGPA & Degree Score
                      </div>
                      <p className="text-[11px] text-emerald-700 mt-1">
                        Consistently high degree marks significantly increased positive placement likelihood.
                      </p>
                    </div>
                    <div className="p-3 rounded-xl bg-blue-50/60 border border-blue-100">
                      <div className="flex items-center gap-1.5 text-blue-800 text-xs font-bold">
                        <Briefcase className="w-3.5 h-3.5 text-blue-600" />
                        Practical Internship Experience
                      </div>
                      <p className="text-[11px] text-blue-700 mt-1">
                        Industry project exposure scored above median benchmark.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-center py-8 px-4 rounded-2xl bg-slate-50/60 border border-dashed border-slate-200">
                <div className="w-12 h-12 rounded-2xl bg-slate-100 text-slate-500 mx-auto flex items-center justify-center mb-3">
                  <Activity className="w-6 h-6" />
                </div>
                <h3 className="text-sm font-bold text-slate-800">No Historical Predictions Generated Yet</h3>
                <p className="text-xs text-slate-500 max-w-md mx-auto mt-1 mb-4">
                  Run your first simulation using your verified academic scores, technical portfolio, and internship credentials.
                </p>
                <Link
                  to="/student/prediction"
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold text-white bg-slate-900 hover:bg-slate-800 shadow-xs transition-colors"
                >
                  <Sparkles className="w-3.5 h-3.5 text-blue-300" />
                  Run Placement Simulation
                </Link>
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Next Recruitment Milestone Card */}
        <div className="bg-white rounded-3xl border border-slate-200/80 p-6 shadow-xs card-lift flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-4 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4 text-slate-500" />
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700">Upcoming Milestones</h3>
              </div>
              <span className="text-[10px] font-bold bg-slate-100 text-slate-600 px-2 py-0.5 rounded-full">
                Semester 8
              </span>
            </div>

            <div className="mt-4 space-y-3.5">
              <div className="p-3 rounded-2xl bg-slate-50 border border-slate-100 flex items-start gap-3">
                <div className="w-8 h-8 rounded-xl bg-blue-100 text-blue-700 flex items-center justify-center flex-shrink-0 text-xs font-bold">
                  01
                </div>
                <div>
                  <h4 className="text-xs font-bold text-slate-800">Mock Technical Evaluation</h4>
                  <p className="text-[11px] text-slate-500 mt-0.5">Algorithms, System Design & Aptitude test</p>
                  <span className="inline-block mt-1.5 text-[10px] font-semibold text-blue-600 bg-blue-50 px-2 py-0.5 rounded">
                    Scheduled: Friday, 10:00 AM
                  </span>
                </div>
              </div>

              <div className="p-3 rounded-2xl bg-slate-50 border border-slate-100 flex items-start gap-3">
                <div className="w-8 h-8 rounded-xl bg-emerald-100 text-emerald-700 flex items-center justify-center flex-shrink-0 text-xs font-bold">
                  02
                </div>
                <div>
                  <h4 className="text-xs font-bold text-slate-800">Resume & GitHub Audit</h4>
                  <p className="text-[11px] text-slate-500 mt-0.5">Institutional TPO profile verification</p>
                  <span className="inline-block mt-1.5 text-[10px] font-semibold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                    Verified by TPO Head
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div className="pt-5 mt-4 border-t border-slate-100">
            <Link
              to="/student/history"
              className="w-full inline-flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl text-xs font-bold text-slate-700 bg-slate-100 hover:bg-slate-200/90 hover:text-slate-900 transition-all duration-180 ease-out hover:-translate-y-0.5 active:translate-y-0 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none group"
            >
              <Layers className="w-3.5 h-3.5 text-slate-500 group-hover:text-slate-800 group-hover:scale-105 transition-all duration-180" />
              View Complete Prediction Logs
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}
