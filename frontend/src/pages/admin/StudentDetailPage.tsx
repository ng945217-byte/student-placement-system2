import { useState, useEffect, useCallback } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import {
  ArrowLeft,
  Brain,
  GraduationCap,
  Code2,
  FolderGit2,
  Briefcase,
  User,
  Phone,
  Mail,
  MapPin,
  Calendar,
  AlertCircle,
  ExternalLink,
  RefreshCw,
  Loader2,
  CheckCircle2,
  Clock,
  History,
  ShieldAlert,
} from 'lucide-react'
import { adminService } from '../../api/adminService'
import { StatusBadge } from '../../components/common/StatusBadge'
import type { StudentDossier } from '../../types'

export default function StudentDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()

  const [dossier, setDossier] = useState<StudentDossier | null>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError] = useState<string | null>(null)
  const [is404, setIs404] = useState<boolean>(false)

  const fetchDossier = useCallback(async () => {
    if (!id || isNaN(Number(id))) {
      setIs404(true)
      setLoading(false)
      setError('Invalid student identifier provided in URL.')
      return
    }

    setLoading(true)
    setError(null)
    setIs404(false)

    try {
      const data = await adminService.getStudentDetail(Number(id))
      setDossier(data)
    } catch (err: any) {
      if (err.response?.status === 404) {
        setIs404(true)
        setError(err.response?.data?.detail || `Student record with ID #${id} was not found.`)
      } else if (err.response?.status === 401 || err.response?.status === 403) {
        setError(err.response?.data?.detail || 'Unauthorized: Administrative privileges required.')
      } else {
        setError(err.response?.data?.detail || err.message || 'Failed to load student placement dossier.')
      }
    } finally {
      setLoading(false)
    }
  }, [id])

  useEffect(() => {
    fetchDossier()
  }, [fetchDossier])

  // 1. Loading State
  if (loading) {
    return (
      <div className="min-h-[60vh] flex flex-col items-center justify-center space-y-4">
        <div className="p-4 bg-white rounded-2xl border border-slate-200 shadow-xs flex flex-col items-center">
          <Loader2 className="w-8 h-8 animate-spin text-slate-800 mb-3" />
          <p className="text-sm font-semibold text-slate-800">Retrieving Candidate Dossier...</p>
          <p className="text-xs text-slate-500 mt-1">Connecting to live institutional database for ID #{id}</p>
        </div>
      </div>
    )
  }

  // 2. 404 Not Found State
  if (is404) {
    return (
      <div className="max-w-2xl mx-auto py-12 px-4 text-center">
        <div className="bg-white rounded-2xl border border-slate-200 p-8 shadow-xs">
          <div className="w-12 h-12 rounded-full bg-amber-50 text-amber-600 flex items-center justify-center mx-auto mb-4 border border-amber-200">
            <ShieldAlert className="w-6 h-6" />
          </div>
          <h2 className="text-xl font-bold text-slate-900 mb-2">Student Record Not Found</h2>
          <p className="text-xs text-slate-600 mb-6 max-w-md mx-auto">
            {error || `No candidate matches the identifier #${id}. The student profile may have been removed or never registered.`}
          </p>
          <div className="flex items-center justify-center gap-3">
            <button
              type="button"
              onClick={() => navigate('/admin/students')}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-colors shadow-xs"
            >
              <ArrowLeft className="w-4 h-4" />
              <span>Back to Student Directory</span>
            </button>
            <button
              type="button"
              onClick={fetchDossier}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 transition-colors"
            >
              <RefreshCw className="w-4 h-4" />
              <span>Retry</span>
            </button>
          </div>
        </div>
      </div>
    )
  }

  // 3. General Error State
  if (error || !dossier) {
    return (
      <div className="max-w-2xl mx-auto py-12 px-4 text-center">
        <div className="bg-white rounded-2xl border border-rose-200 p-8 shadow-xs bg-rose-50/20">
          <div className="w-12 h-12 rounded-full bg-rose-50 text-rose-600 flex items-center justify-center mx-auto mb-4 border border-rose-200">
            <AlertCircle className="w-6 h-6" />
          </div>
          <h2 className="text-xl font-bold text-slate-900 mb-2">Failed to Load Candidate Details</h2>
          <p className="text-xs text-rose-700 mb-6 max-w-md mx-auto font-mono">
            {error || 'An unexpected error occurred while communicating with the backend server.'}
          </p>
          <div className="flex items-center justify-center gap-3">
            <button
              type="button"
              onClick={() => navigate('/admin/students')}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 transition-colors"
            >
              <ArrowLeft className="w-4 h-4" />
              <span>Back to Directory</span>
            </button>
            <button
              type="button"
              onClick={fetchDossier}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-colors shadow-xs"
            >
              <RefreshCw className="w-4 h-4" />
              <span>Try Again</span>
            </button>
          </div>
        </div>
      </div>
    )
  }

  const { profile, academics, skills, projects, internships, predictions, latest_prediction, placement_outcome } = dossier

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-12">
      {/* Top Header & Breadcrumb Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <div className="flex items-center gap-2 text-xs text-slate-500 mb-1">
            <Link to="/admin/dashboard" className="hover:text-slate-900 transition-colors">
              Governance
            </Link>
            <span>/</span>
            <Link to="/admin/students" className="hover:text-slate-900 transition-colors">
              Student Directory
            </Link>
            <span>/</span>
            <span className="font-semibold text-slate-800">Inspect Dossier</span>
          </div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight flex items-center gap-2.5">
            <span>{profile.full_name}</span>
            <span className="text-xs font-mono font-medium px-2 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200">
              ID #{profile.id}
            </span>
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Comprehensive placement verification dossier and AI evaluation record.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            type="button"
            onClick={() => navigate('/admin/students')}
            className="btn-interactive inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs font-semibold text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 hover:border-slate-400 transition-all duration-180 shadow-2xs"
          >
            <ArrowLeft className="w-4 h-4 text-slate-500" />
            <span>Student Directory</span>
          </button>
          <button
            type="button"
            onClick={fetchDossier}
            className="btn-interactive inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs font-semibold text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 hover:border-slate-400 transition-all duration-180 shadow-2xs"
            title="Reload student data from database"
          >
            <RefreshCw className="w-4 h-4 text-slate-500" />
            <span className="hidden sm:inline">Refresh Data</span>
          </button>
        </div>
      </div>

      {/* Hero Overview Banner */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-xl bg-slate-900 text-white flex items-center justify-center font-bold text-lg shadow-sm shrink-0">
              {profile.full_name ? profile.full_name.charAt(0).toUpperCase() : 'S'}
            </div>
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="text-base font-bold text-slate-900">{profile.full_name}</h2>
                <StatusBadge status={profile.placement_status} size="sm" />
                <span
                  className={`inline-flex items-center px-2 py-0.5 rounded text-[10px] font-bold border ${
                    profile.profile_completion_status === 'Complete'
                      ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                      : profile.profile_completion_status === 'In Progress'
                      ? 'bg-blue-50 text-blue-700 border-blue-200'
                      : 'bg-slate-100 text-slate-600 border-slate-200'
                  }`}
                >
                  {profile.profile_completion_status || 'In Progress'}
                </span>
              </div>
              <div className="flex flex-wrap items-center gap-x-4 gap-y-1 mt-1.5 text-xs text-slate-500">
                <span className="flex items-center gap-1 font-mono">
                  <Mail className="w-3.5 h-3.5 text-slate-400" />
                  {profile.email}
                </span>
                <span className="flex items-center gap-1 font-mono">
                  <span className="text-slate-400 font-medium">Roll:</span>
                  <strong className="text-slate-700">{profile.roll_number || 'Not Provided'}</strong>
                </span>
                <span className="flex items-center gap-1">
                  <span className="text-slate-400 font-medium">Dept:</span>
                  <span className="font-semibold text-slate-700">{profile.department || 'Not Provided'}</span>
                </span>
                <span className="flex items-center gap-1">
                  <span className="text-slate-400 font-medium">Batch:</span>
                  <span className="text-slate-700">{profile.batch || 'Not Provided'}</span>
                </span>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-3 pt-3 md:pt-0 border-t md:border-t-0 border-slate-100">
            <div className="text-right">
              <span className="text-[10px] uppercase font-bold text-slate-400 block">Registration Date</span>
              <span className="text-xs font-mono text-slate-700 font-medium">
                {profile.created_at ? new Date(profile.created_at).toLocaleDateString() : 'Not Recorded'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Grid: Main Information Sections */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column (2 Cols): AI Assessment & Academic Records */}
        <div className="lg:col-span-2 space-y-6">
          {/* Section 1: Placement Probability & AI Assessment */}
          <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <Brain className="w-5 h-5 text-purple-600" />
                <h3 className="font-bold text-slate-900 text-sm">
                  Placement Probability & AI Assessment
                </h3>
              </div>
              {latest_prediction && (
                <span className="text-xs font-mono text-slate-500 bg-slate-50 px-2 py-0.5 rounded border border-slate-200">
                  Model: {latest_prediction.model_version || 'SVM Champion (v2.0)'}
                </span>
              )}
            </div>

            {latest_prediction ? (
              <div className="space-y-4">
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3.5">
                  <div className="bg-slate-50/80 p-4 rounded-xl border border-slate-200 shadow-2xs">
                    <span className="text-[10px] uppercase font-bold text-slate-400 block tracking-wider">
                      Calibrated Probability
                    </span>
                    <div className="flex items-baseline gap-2 mt-1">
                      <span className="text-2xl font-bold font-mono text-slate-900">
                        {latest_prediction.placement_probability != null
                          ? `${(latest_prediction.placement_probability * 100).toFixed(1)}%`
                          : 'Not Provided'}
                      </span>
                      <span
                        className={`text-xs font-bold px-2 py-0.5 rounded border ${
                          (latest_prediction.placement_probability ?? 0) >= 0.6
                            ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                            : 'bg-rose-50 text-rose-700 border-rose-200'
                        }`}
                      >
                        {latest_prediction.predicted_outcome ||
                          ((latest_prediction.placement_probability ?? 0) >= 0.6 ? 'Placed' : 'Not Placed')}
                      </span>
                    </div>
                  </div>

                  <div className="bg-slate-50/80 p-4 rounded-xl border border-slate-200 shadow-2xs">
                    <span className="text-[10px] uppercase font-bold text-slate-400 block tracking-wider">
                      Assessment Date
                    </span>
                    <span className="font-mono text-slate-800 text-xs font-medium block mt-1.5">
                      {latest_prediction.created_at
                        ? new Date(latest_prediction.created_at).toLocaleString()
                        : 'Not Recorded'}
                    </span>
                  </div>

                  <div className="bg-slate-50/80 p-4 rounded-xl border border-slate-200 shadow-2xs">
                    <span className="text-[10px] uppercase font-bold text-slate-400 block tracking-wider">
                      Inference Evaluations
                    </span>
                    <span className="font-semibold text-slate-900 text-sm block mt-1">
                      {predictions?.length || 1} Assessment Recorded
                    </span>
                  </div>
                </div>

                {latest_prediction.input_features && (
                  <div className="p-3 bg-slate-50/60 rounded-xl border border-slate-100 text-xs">
                    <span className="text-[10px] uppercase font-bold text-slate-400 block mb-1">
                      Evaluated Inference Features
                    </span>
                    <p className="font-mono text-[11px] text-slate-600 truncate">
                      {typeof latest_prediction.input_features === 'string'
                        ? latest_prediction.input_features
                        : JSON.stringify(latest_prediction.input_features)}
                    </p>
                  </div>
                )}
              </div>
            ) : (
              <div className="p-4 bg-slate-50 rounded-xl border border-slate-200 flex items-start gap-3">
                <AlertCircle className="w-5 h-5 text-slate-400 shrink-0 mt-0.5" />
                <div>
                  <span className="font-bold text-slate-800 block text-xs">
                    Prediction Not Available
                  </span>
                  <p className="text-slate-500 text-xs mt-0.5">
                    This candidate has not yet generated a placement prediction assessment. Once the student initiates inference in their portal, the calibrated probability score, SHAP explanation, and feature breakdown will display here.
                  </p>
                </div>
              </div>
            )}
          </div>

          {/* Section 2: Academic Milestone Records & Metrics */}
          <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-4">
            <div className="flex items-center gap-2 pb-3 border-b border-slate-100">
              <GraduationCap className="w-5 h-5 text-emerald-600" />
              <h3 className="font-bold text-slate-900 text-sm">
                Academic Milestones & Cumulative Performance
              </h3>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3.5 bg-slate-50/70 p-4 rounded-xl border border-slate-200/60">
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block">Current CGPA</span>
                <span className="text-base font-bold text-slate-900 mt-0.5 block">
                  {academics?.current_cgpa != null && academics.current_cgpa > 0
                    ? `${academics.current_cgpa.toFixed(2)} / 10`
                    : profile.degree_percentage
                    ? `${((profile.degree_percentage) / 10).toFixed(2)} / 10`
                    : <span className="text-slate-400 font-normal text-xs">Not Provided</span>}
                </span>
              </div>
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block">Active Backlogs</span>
                <span
                  className={`text-base font-bold mt-0.5 block ${
                    (academics?.active_backlogs ?? 0) === 0 ? 'text-emerald-700' : 'text-rose-700'
                  }`}
                >
                  {academics?.active_backlogs ?? 0}
                </span>
              </div>
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block">History Backlogs</span>
                <span className="text-base font-bold text-slate-700 mt-0.5 block">
                  {academics?.history_backlogs ?? 0}
                </span>
              </div>
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block">Work Experience</span>
                <span className="text-base font-bold text-slate-800 mt-0.5 block">
                  {profile.work_experience ? 'Yes' : 'No'}
                </span>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div className="p-3.5 rounded-xl border border-slate-200/80 bg-white">
                <span className="text-[10px] uppercase font-bold text-slate-400 block">10th / Secondary</span>
                <span className="font-bold text-slate-900 text-sm block mt-0.5">
                  {academics?.ssc_percentage != null && academics.ssc_percentage > 0
                    ? `${academics.ssc_percentage}%`
                    : profile.ssc_percentage != null && profile.ssc_percentage > 0
                    ? `${profile.ssc_percentage}%`
                    : 'Not Provided'}
                </span>
                <span className="text-[11px] text-slate-500 block mt-1">
                  Board: {academics?.ssc_board || 'Not Provided'}
                </span>
              </div>

              <div className="p-3.5 rounded-xl border border-slate-200/80 bg-white">
                <span className="text-[10px] uppercase font-bold text-slate-400 block">12th / Higher Sec</span>
                <span className="font-bold text-slate-900 text-sm block mt-0.5">
                  {academics?.hsc_percentage != null && academics.hsc_percentage > 0
                    ? `${academics.hsc_percentage}%`
                    : profile.hsc_percentage != null && profile.hsc_percentage > 0
                    ? `${profile.hsc_percentage}%`
                    : 'Not Provided'}
                </span>
                <span className="text-[11px] text-slate-500 block mt-1 truncate">
                  Stream: {academics?.hsc_stream || 'Not Provided'}
                </span>
              </div>

              <div className="p-3.5 rounded-xl border border-slate-200/80 bg-white">
                <span className="text-[10px] uppercase font-bold text-slate-400 block">Degree Aggregate</span>
                <span className="font-bold text-slate-900 text-sm block mt-0.5">
                  {academics?.degree_percentage != null && academics.degree_percentage > 0
                    ? `${academics.degree_percentage}%`
                    : profile.degree_percentage != null && profile.degree_percentage > 0
                    ? `${profile.degree_percentage}%`
                    : 'Not Provided'}
                </span>
                <span className="text-[11px] text-slate-500 block mt-1 truncate">
                  Type: {academics?.degree_type || profile.degree_type || 'Not Provided'}
                </span>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
              <div className="p-3 rounded-xl border border-slate-100 bg-slate-50/50 flex items-center justify-between">
                <div>
                  <span className="text-[10px] uppercase font-bold text-slate-400 block">Aptitude Score</span>
                  <span className="text-xs font-semibold text-slate-800">
                    {academics?.aptitude_score != null ? `${academics.aptitude_score} / 100` : 'Not Provided'}
                  </span>
                </div>
              </div>
              <div className="p-3 rounded-xl border border-slate-100 bg-slate-50/50 flex items-center justify-between">
                <div>
                  <span className="text-[10px] uppercase font-bold text-slate-400 block">Communication Rating</span>
                  <span className="text-xs font-semibold text-slate-800">
                    {academics?.communication_rating != null ? `${academics.communication_rating} / 5.0` : 'Not Provided'}
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Section 3: Project Portfolio */}
          <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <FolderGit2 className="w-5 h-5 text-amber-600" />
                <h3 className="font-bold text-slate-900 text-sm">
                  Engineering Projects Portfolio
                </h3>
              </div>
              <span className="text-xs font-mono text-slate-500">
                {projects?.length || 0} Project Records
              </span>
            </div>

            {projects && projects.length > 0 ? (
              <div className="space-y-3">
                {projects.map((proj) => (
                  <div
                    key={proj.id}
                    className="p-4 rounded-xl border border-slate-200 bg-white hover:border-slate-300 transition-colors shadow-2xs"
                  >
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <h4 className="font-bold text-slate-900 text-xs">{proj.title}</h4>
                        <span className="text-[11px] text-slate-400 font-medium">
                          Category: {proj.category || 'Engineering'}
                        </span>
                      </div>
                      <div className="flex items-center gap-2">
                        {proj.github_url && (
                          <a
                            href={proj.github_url}
                            target="_blank"
                            rel="noreferrer"
                            className="text-slate-500 hover:text-slate-900 inline-flex items-center gap-1 text-[11px] px-2 py-1 rounded bg-slate-100 hover:bg-slate-200 transition-colors font-medium"
                          >
                            <ExternalLink className="w-3.5 h-3.5" />
                            <span>Repository</span>
                          </a>
                        )}
                        {proj.live_url && (
                          <a
                            href={proj.live_url}
                            target="_blank"
                            rel="noreferrer"
                            className="text-slate-500 hover:text-slate-900 inline-flex items-center gap-1 text-[11px] px-2 py-1 rounded bg-slate-100 hover:bg-slate-200 transition-colors font-medium"
                          >
                            <ExternalLink className="w-3.5 h-3.5" />
                            <span>Live Demo</span>
                          </a>
                        )}
                      </div>
                    </div>

                    <p className="text-slate-600 mt-2 text-xs leading-relaxed">
                      {proj.description || 'No description provided.'}
                    </p>

                    {Array.isArray(proj.tech_stack) && proj.tech_stack.length > 0 && (
                      <div className="flex flex-wrap gap-1.5 mt-3">
                        {proj.tech_stack.map((t, idx) => (
                          <span
                            key={idx}
                            className="text-[10px] font-mono font-medium px-2 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200/60"
                          >
                            {t}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-slate-400 text-xs italic py-2">
                Not Provided (No engineering projects recorded yet)
              </p>
            )}
          </div>

          {/* Section 4: Internships & Practical Experience */}
          <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <Briefcase className="w-5 h-5 text-teal-600" />
                <h3 className="font-bold text-slate-900 text-sm">
                  Internships & Industry Experience
                </h3>
              </div>
              <span className="text-xs font-mono text-slate-500">
                {internships?.length || 0} Records
              </span>
            </div>

            {internships && internships.length > 0 ? (
              <div className="space-y-3">
                {internships.map((intern) => (
                  <div
                    key={intern.id}
                    className="p-4 rounded-xl border border-slate-200 bg-white shadow-2xs"
                  >
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <h4 className="font-bold text-slate-900 text-xs">{intern.title}</h4>
                        <span className="text-xs font-semibold text-teal-700 block mt-0.5">
                          {intern.organization}
                        </span>
                      </div>
                      {intern.duration && (
                        <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-slate-100 text-slate-600 font-medium">
                          {intern.duration}
                        </span>
                      )}
                    </div>
                    {intern.description && (
                      <p className="text-slate-600 mt-2 text-xs leading-relaxed">
                        {intern.description}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-slate-400 text-xs italic py-2">
                Not Provided (No internships recorded yet)
              </p>
            )}
          </div>

          {/* Section 5: Prediction History Timeline */}
          {predictions && predictions.length > 0 && (
            <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <History className="w-5 h-5 text-blue-600" />
                  <h3 className="font-bold text-slate-900 text-sm">
                    Historical Prediction Assessments
                  </h3>
                </div>
                <span className="text-xs font-mono text-slate-500">
                  {predictions.length} Run{predictions.length !== 1 ? 's' : ''}
                </span>
              </div>

              <div className="divide-y divide-slate-100">
                {predictions.map((p, idx) => (
                  <div key={p.id || idx} className="py-3 flex items-center justify-between gap-3">
                    <div>
                      <div className="flex items-center gap-2">
                        <span
                          className={`text-xs font-bold px-2 py-0.5 rounded border ${
                            p.predicted_outcome === 'Placed'
                              ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                              : 'bg-rose-50 text-rose-700 border-rose-200'
                          }`}
                        >
                          {p.predicted_outcome}
                        </span>
                        <span className="font-mono font-bold text-slate-900 text-xs">
                          {p.placement_probability != null
                            ? `${(p.placement_probability * 100).toFixed(1)}%`
                            : 'N/A'}
                        </span>
                        <span className="text-[11px] text-slate-400 font-mono">
                          ({p.model_version || 'Production Model'})
                        </span>
                      </div>
                      <span className="text-[11px] text-slate-400 block mt-0.5">
                        {p.created_at ? new Date(p.created_at).toLocaleString() : 'Not recorded'}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Right Column (1 Col): Personal Details, Skills & Placement Status */}
        <div className="space-y-6">
          {/* Personal Information & Contact */}
          <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-4">
            <div className="flex items-center gap-2 pb-3 border-b border-slate-100">
              <User className="w-5 h-5 text-blue-600" />
              <h3 className="font-bold text-slate-900 text-sm">
                Candidate Profile Details
              </h3>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block">Full Name</span>
                <span className="font-semibold text-slate-900 text-xs block mt-0.5">{profile.full_name}</span>
              </div>
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block">Email Address</span>
                <span className="font-mono text-slate-700 text-xs block mt-0.5">{profile.email}</span>
              </div>
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block">Roll / PRN Number</span>
                <span className="font-mono text-slate-700 text-xs block mt-0.5">
                  {profile.roll_number || <span className="text-slate-400 italic">Not Provided</span>}
                </span>
              </div>
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block">Phone Number</span>
                <span className="font-mono text-slate-700 text-xs block mt-0.5">
                  {profile.phone || <span className="text-slate-400 italic">Not Provided</span>}
                </span>
              </div>
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block">Gender</span>
                <span className="text-slate-800 text-xs block mt-0.5">
                  {profile.gender || <span className="text-slate-400 italic">Not Provided</span>}
                </span>
              </div>
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block">Department</span>
                <span className="text-slate-800 text-xs block mt-0.5">{profile.department || 'Not Provided'}</span>
              </div>
              <div>
                <span className="text-[10px] uppercase font-bold text-slate-400 block">Batch</span>
                <span className="text-slate-800 text-xs block mt-0.5">{profile.batch || 'Not Provided'}</span>
              </div>

              {profile.address && (
                <div className="pt-2 border-t border-slate-100">
                  <span className="text-[10px] uppercase font-bold text-slate-400 block">Residential Address</span>
                  <div className="flex items-start gap-1.5 text-slate-600 mt-1">
                    <MapPin className="w-3.5 h-3.5 text-slate-400 shrink-0 mt-0.5" />
                    <span>{profile.address}</span>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Technical Skills Competencies */}
          <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <Code2 className="w-5 h-5 text-indigo-600" />
                <h3 className="font-bold text-slate-900 text-sm">
                  Technical Competencies
                </h3>
              </div>
              <span className="text-xs font-mono text-slate-400">
                {skills?.length || 0} Registered
              </span>
            </div>

            {skills && skills.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {skills.map((s) => (
                  <div
                    key={s.id}
                    className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border border-slate-200 bg-slate-50 text-xs"
                  >
                    <span className="font-semibold text-slate-800">{s.name}</span>
                    <span
                      className={`text-[9px] font-bold px-1.5 py-0.5 rounded border ${
                        s.proficiency === 'Advanced'
                          ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                          : s.proficiency === 'Intermediate'
                          ? 'bg-blue-50 text-blue-700 border-blue-200'
                          : 'bg-slate-100 text-slate-600 border-slate-200'
                      }`}
                    >
                      {s.proficiency}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-slate-400 text-xs italic py-2">
                Not Provided (No technical skills added yet)
              </p>
            )}
          </div>

          {/* Placement Confirmation Status */}
          <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs space-y-4">
            <div className="flex items-center gap-2 pb-3 border-b border-slate-100">
              <CheckCircle2 className="w-5 h-5 text-emerald-600" />
              <h3 className="font-bold text-slate-900 text-sm">
                Recruitment & Placement Status
              </h3>
            </div>

            {placement_outcome ? (
              <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-xl space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-emerald-950 uppercase tracking-wider">
                    Official Offer Confirmed
                  </span>
                  <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded bg-emerald-100 text-emerald-900 border border-emerald-300">
                    {placement_outcome.status}
                  </span>
                </div>
                <div className="text-xs text-emerald-900">
                  <p>
                    Recruiter: <strong>{placement_outcome.company}</strong>
                  </p>
                  <p className="mt-0.5">
                    Package: <strong>₹{placement_outcome.package_lpa} LPA</strong>
                  </p>
                  {placement_outcome.role_title && (
                    <p className="mt-0.5 text-[11px] text-emerald-800">
                      Designation: {placement_outcome.role_title}
                    </p>
                  )}
                </div>
              </div>
            ) : (
              <div className="p-4 bg-slate-50 border border-slate-200 rounded-xl">
                <div className="flex items-center justify-between mb-1">
                  <span className="font-bold text-slate-800 text-xs">
                    Pipeline Status: {profile.placement_status}
                  </span>
                  <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-slate-200 text-slate-700">
                    Active Drive
                  </span>
                </div>
                <p className="text-slate-500 text-xs mt-1">
                  Candidate is registered for on-campus drives. No official external offer has been locked yet.
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
