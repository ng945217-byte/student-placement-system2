import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import {
  Clock,
  Brain,
  CheckCircle2,
  XCircle,
  Eye,
  Loader2,
  AlertCircle,
  Sparkles,
  X,
} from 'lucide-react'
import { predictionService, type PredictionHistoryRecord } from '../../api/predictionService'
import type { PredictionResult } from '../../types'
import { FeaturePerformanceCard } from '../../components/prediction/FeaturePerformanceCard'
import { ShapAttributionCard } from '../../components/prediction/ShapAttributionCard'

export default function HistoryPage() {
  const [history, setHistory] = useState<PredictionHistoryRecord[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedPrediction, setSelectedPrediction] = useState<PredictionResult | null>(null)
  const [loadingDetail, setLoadingDetail] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    async function fetchHistory() {
      try {
        const data = await predictionService.getHistory()
        setHistory(data)
      } catch {
        setError('Failed to load prediction history.')
      } finally {
        setLoading(false)
      }
    }
    fetchHistory()
  }, [])

  const handleViewDetail = async (id: number) => {
    setLoadingDetail(true)
    try {
      const res = await predictionService.getPrediction(id)
      setSelectedPrediction(res)
    } catch {
      alert('Unable to retrieve prediction detail.')
    } finally {
      setLoadingDetail(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
            Prediction Log & Audit History
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Historical submissions and trial evaluations conducted across academic terms.
          </p>
        </div>
        <Link
          to="/student/prediction"
          className="btn-interactive inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 shadow-md shadow-slate-900/10 group cursor-pointer"
        >
          <Sparkles className="w-4 h-4 text-blue-300 group-hover:scale-115 transition-transform duration-180" />
          <span>New Simulation</span>
        </Link>
      </div>

      {loading ? (
        <div className="bg-white rounded-2xl border border-slate-200/80 p-12 text-center flex flex-col items-center justify-center">
          <Loader2 className="w-6 h-6 animate-spin text-slate-600 mb-2" />
          <span className="text-xs text-slate-500">Loading prediction archive...</span>
        </div>
      ) : error ? (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-rose-600" />
          <span>{error}</span>
        </div>
      ) : history.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200/80 p-12 text-center flex flex-col items-center justify-center">
          <div className="w-12 h-12 rounded-xl bg-slate-100 flex items-center justify-center text-slate-500 mb-3">
            <Brain className="w-6 h-6" />
          </div>
          <h3 className="text-sm font-bold text-slate-900">No Predictions Recorded Yet</h3>
          <p className="text-xs text-slate-500 mt-1 max-w-sm">
            You haven't run any placement simulations yet. Head over to the simulator to evaluate your feature profile.
          </p>
          <Link
            to="/student/prediction"
            className="mt-4 px-4 py-2 rounded-lg text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-colors"
          >
            Launch First Simulation
          </Link>
        </div>
      ) : (
        <div className="bg-white rounded-2xl border border-slate-200/80 overflow-hidden shadow-xs">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50/80 text-slate-500 font-semibold border-b border-slate-200 uppercase tracking-wider text-[10px]">
                <tr>
                  <th className="px-5 py-3.5">Submission Ref</th>
                  <th className="px-5 py-3.5">Timestamp</th>
                  <th className="px-5 py-3.5">Predicted Outcome</th>
                  <th className="px-5 py-3.5">Probability</th>
                  <th className="px-5 py-3.5">Decision Threshold</th>
                  <th className="px-5 py-3.5">Model Version</th>
                  <th className="px-5 py-3.5 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {history.map((item) => {
                  const isPlaced = item.predicted_outcome === 'Placed'
                  const prob = item.placement_probability !== undefined && item.placement_probability !== null
                    ? `${(item.placement_probability * 100).toFixed(1)}%`
                    : 'N/A'

                  return (
                    <tr key={item.id} className="hover:bg-slate-50/60 transition-colors">
                      <td className="px-5 py-4 font-mono font-bold text-slate-900">
                        #{item.id}
                      </td>
                      <td className="px-5 py-4 text-slate-500 flex items-center gap-1.5 whitespace-nowrap">
                        <Clock className="w-3.5 h-3.5 text-slate-400" />
                        {item.created_at ? new Date(item.created_at).toLocaleString() : 'N/A'}
                      </td>
                      <td className="px-5 py-4 whitespace-nowrap">
                        <span
                          className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold ${
                            isPlaced
                              ? 'bg-emerald-100 text-emerald-800'
                              : 'bg-rose-100 text-rose-800'
                          }`}
                        >
                          {isPlaced ? <CheckCircle2 className="w-3.5 h-3.5" /> : <XCircle className="w-3.5 h-3.5" />}
                          {item.predicted_outcome}
                        </span>
                      </td>
                      <td className="px-5 py-4 font-mono font-bold text-slate-900 whitespace-nowrap">
                        {prob}
                      </td>
                      <td className="px-5 py-4 font-mono text-slate-500 whitespace-nowrap">
                        &ge; {((item.decision_threshold || 0.6) * 100).toFixed(0)}%
                      </td>
                      <td className="px-5 py-4 font-mono text-slate-600 whitespace-nowrap max-w-xs truncate">
                        {item.model_version || 'SVM Production'}
                      </td>
                      <td className="px-5 py-4 text-right">
                        <button
                          type="button"
                          onClick={() => handleViewDetail(item.id)}
                          disabled={loadingDetail}
                          className="btn-interactive inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200/90 hover:text-slate-900 group/view shadow-2xs cursor-pointer"
                        >
                          <Eye className="w-4 h-4 text-slate-500 group-hover/view:text-slate-900 group-hover/view:scale-115 transition-all duration-180" />
                          <span>SHAP View</span>
                        </button>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>

          <div className="p-4 border-t border-slate-100 bg-slate-50/40 text-[11px] text-slate-500 flex items-center justify-between">
            <span>Archived records: <strong>{history.length}</strong></span>
            <span>Audited & verified against trained champion models</span>
          </div>
        </div>
      )}

      {/* SHAP Detail Modal */}
      {selectedPrediction && (
        <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4 overscroll-contain">
          <div className="bg-white rounded-2xl border border-slate-200 shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto overscroll-contain p-6 space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <Brain className="w-5 h-5 text-blue-600" />
                <h3 className="text-base font-bold text-slate-900">
                  Prediction Audit Dossier #{selectedPrediction.id}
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
                <span className="text-slate-500 block mb-0.5">Predicted Outcome:</span>
                <span className="font-bold text-slate-900 text-sm">
                  {selectedPrediction.predicted_outcome}
                </span>
              </div>
              <div>
                <span className="text-slate-500 block mb-0.5">Placement Probability:</span>
                <span className="font-mono font-bold text-slate-900 text-sm">
                  {(selectedPrediction.placement_probability * 100).toFixed(1)}%
                </span>
              </div>
              <div>
                <span className="text-slate-500 block mb-0.5">Model Architecture:</span>
                <span className="font-mono text-slate-700">
                  {selectedPrediction.model_name} ({selectedPrediction.model_version})
                </span>
              </div>
              <div>
                <span className="text-slate-500 block mb-0.5">Decision Threshold:</span>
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

            {/* Recommendations */}
            {selectedPrediction.recommendations && selectedPrediction.recommendations.length > 0 && (
              <div>
                <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-2">
                  Actionable Recommendations
                </h4>
                <div className="space-y-2">
                  {selectedPrediction.recommendations.map((r, i) => (
                    <div key={i} className="p-3 rounded-lg border border-slate-200 bg-slate-50/50 text-xs">
                      <div className="font-bold text-slate-900 mb-0.5">{r.title || r.area}</div>
                      <p className="text-slate-600">{r.message || r.suggestion}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="pt-3 border-t border-slate-100 flex justify-end">
              <button
                onClick={() => setSelectedPrediction(null)}
                className="px-4 py-2 rounded-lg text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800"
              >
                Close Dossier
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
