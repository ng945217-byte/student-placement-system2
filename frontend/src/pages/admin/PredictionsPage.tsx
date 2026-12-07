import { useState, useEffect } from 'react'
import {
  Brain,
  CheckCircle2,
  XCircle,
  Search,
  Loader2,
  Eye,
  X,
  Users,
} from 'lucide-react'
import { StatCard } from '../../components/common/StatCard'
import { predictionService, type AdminPredictionAuditRow } from '../../api/predictionService'
import type { PredictionResult } from '../../types'
import { FeaturePerformanceCard } from '../../components/prediction/FeaturePerformanceCard'
import { ShapAttributionCard } from '../../components/prediction/ShapAttributionCard'

export default function PredictionsPage() {
  const [predictions, setPredictions] = useState<AdminPredictionAuditRow[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [selectedPrediction, setSelectedPrediction] = useState<PredictionResult | null>(null)
  const [loadingDetail, setLoadingDetail] = useState(false)

  const fetchPredictions = async (searchQuery: string = '') => {
    setLoading(true)
    try {
      const data = await predictionService.getAdminPredictions({ search: searchQuery })
      setPredictions(data)
    } catch (err) {
      console.error('Failed to load predictions:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchPredictions()
  }, [])

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    fetchPredictions(search)
  }

  const handleViewDetail = async (id: number) => {
    setLoadingDetail(true)
    try {
      const res = await predictionService.getPrediction(id)
      setSelectedPrediction(res)
    } catch {
      alert('Failed to load full prediction details.')
    } finally {
      setLoadingDetail(false)
    }
  }

  // Summary counts
  const totalPredicted = predictions.length
  const predictedPlacedCount = predictions.filter((p) => p.predicted_outcome === 'Placed').length
  const actualPlacedCount = predictions.filter((p) => p.actual_outcome === 'Placed').length

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
            Placement Prediction Audit Logs
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Compare actual recruitment milestones against model classification outputs across departments.
          </p>
        </div>
      </div>

      {/* Snapshot Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard
          title="Verified Placements"
          value={`${actualPlacedCount} Students`}
          subtitle="Strictly confirmed corporate offers"
          icon={CheckCircle2}
        />
        <StatCard
          title="Model Predicted Placed"
          value={`${predictedPlacedCount} Students`}
          subtitle="Passing calibrated decision threshold"
          icon={Brain}
        />
        <StatCard
          title="Total Predictions Logged"
          value={`${totalPredicted} Evaluations`}
          subtitle="Audited inference transactions"
          icon={Users}
        />
      </div>

      {/* Search and Table */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs overflow-hidden">
        <div className="p-4 border-b border-slate-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <form onSubmit={handleSearchSubmit} className="relative flex-1 max-w-sm group">
            <Search className="w-4 h-4 text-slate-400 group-focus-within:text-blue-600 absolute left-3.5 top-3 transition-colors" />
            <input
              type="text"
              placeholder="Search student, roll number, or department..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-3.5 py-2 text-xs rounded-xl border border-slate-300 hover:border-slate-400 text-slate-900 bg-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900 transition-all shadow-2xs"
            />
          </form>
          <span className="text-xs text-slate-500">
            Showing <strong>{predictions.length}</strong> logged trials
          </span>
        </div>

        {loading ? (
          <div className="p-12 text-center flex flex-col items-center justify-center">
            <Loader2 className="w-6 h-6 animate-spin text-slate-600 mb-2" />
            <span className="text-xs text-slate-500">Loading audit records...</span>
          </div>
        ) : predictions.length === 0 ? (
          <div className="p-12 text-center text-xs text-slate-500">
            No prediction logs found matching your criteria.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50/80 text-slate-500 font-semibold border-b border-slate-200 uppercase tracking-wider text-[10px]">
                <tr>
                  <th className="px-5 py-3.5">Ref ID</th>
                  <th className="px-5 py-3.5">Student / Roll</th>
                  <th className="px-5 py-3.5">Department</th>
                  <th className="px-5 py-3.5">Predicted Outcome</th>
                  <th className="px-5 py-3.5">Estimated Prob</th>
                  <th className="px-5 py-3.5">Verified Status</th>
                  <th className="px-5 py-3.5">Model Engine</th>
                  <th className="px-5 py-3.5 text-right">Audit</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {predictions.map((row) => {
                  const isPlaced = row.predicted_outcome === 'Placed'
                  return (
                    <tr key={row.id} className="hover:bg-slate-50/60 transition-colors">
                      <td className="px-5 py-3.5 font-mono font-bold text-slate-900">
                        #{row.id}
                      </td>
                      <td className="px-5 py-3.5">
                        <div className="font-semibold text-slate-900">{row.student_name}</div>
                        <div className="text-[11px] font-mono text-slate-500">{row.roll_number}</div>
                      </td>
                      <td className="px-5 py-3.5 text-slate-600">{row.department}</td>
                      <td className="px-5 py-3.5">
                        <span
                          className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                            isPlaced
                              ? 'bg-emerald-100 text-emerald-800'
                              : 'bg-rose-100 text-rose-800'
                          }`}
                        >
                          {isPlaced ? <CheckCircle2 className="w-3 h-3" /> : <XCircle className="w-3 h-3" />}
                          {row.predicted_outcome}
                        </span>
                      </td>
                      <td className="px-5 py-3.5 font-mono font-bold text-slate-900">
                        {row.placement_probability !== undefined && row.placement_probability !== null
                          ? `${(row.placement_probability * 100).toFixed(1)}%`
                          : 'N/A'}
                      </td>
                      <td className="px-5 py-3.5">
                        <span className="font-medium text-slate-700">{row.actual_outcome || 'Unknown'}</span>
                      </td>
                      <td className="px-5 py-3.5 font-mono text-slate-500 max-w-[140px] truncate">
                        {row.model_version}
                      </td>
                      <td className="px-5 py-3.5 text-right">
                        <button
                          onClick={() => handleViewDetail(row.id)}
                          disabled={loadingDetail}
                          className="btn-interactive inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200/90 hover:text-slate-900 group/btn shadow-2xs cursor-pointer"
                        >
                          <Eye className="w-4 h-4 text-slate-500 group-hover/btn:text-slate-900 group-hover/btn:scale-115 transition-all duration-180" />
                          <span>View SHAP</span>
                        </button>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Admin Prediction Detail Modal */}
      {selectedPrediction && (
        <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 overscroll-contain">
          <div className="bg-white rounded-2xl border border-slate-200 shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto overscroll-contain p-6 space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <Brain className="w-5 h-5 text-blue-600" />
                <h3 className="text-base font-bold text-slate-900">
                  Administrative Inspection Dossier #{selectedPrediction.id}
                </h3>
              </div>
              <button
                onClick={() => setSelectedPrediction(null)}
                className="p-1 rounded-lg hover:bg-slate-100 text-slate-400 hover:text-slate-700"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="grid grid-cols-2 gap-3 p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-xs">
              <div>
                <span className="text-slate-500 block mb-0.5">Classification:</span>
                <span className="font-bold text-slate-900 text-sm">
                  {selectedPrediction.predicted_outcome}
                </span>
              </div>
              <div>
                <span className="text-slate-500 block mb-0.5">Probability:</span>
                <span className="font-mono font-bold text-slate-900 text-sm">
                  {(selectedPrediction.placement_probability * 100).toFixed(1)}%
                </span>
              </div>
              <div>
                <span className="text-slate-500 block mb-0.5">Model Version:</span>
                <span className="font-mono text-slate-700">
                  {selectedPrediction.model_version}
                </span>
              </div>
              <div>
                <span className="text-slate-500 block mb-0.5">Threshold Applied:</span>
                <span className="font-mono text-slate-700">
                  &ge; {(selectedPrediction.decision_threshold * 100).toFixed(0)}%
                </span>
              </div>
            </div>

            {/* Section 1: Placement Readiness by Feature */}
            {selectedPrediction.feature_scores && selectedPrediction.feature_scores.length > 0 && (
              <FeaturePerformanceCard scores={selectedPrediction.feature_scores} />
            )}

            {/* Section 2: SHAP Attribution Breakdown */}
            <ShapAttributionCard
              contributions={selectedPrediction.shap_contributions}
              explanationStatus={selectedPrediction.explanation_status}
              modelName={selectedPrediction.model_name}
              modelVersion={selectedPrediction.model_version}
            />

            <div className="pt-3 border-t border-slate-100 flex justify-end">
              <button
                onClick={() => setSelectedPrediction(null)}
                className="px-4 py-2 rounded-lg text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800"
              >
                Close Audit View
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
