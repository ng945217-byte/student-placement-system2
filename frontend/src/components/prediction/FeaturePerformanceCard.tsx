import React from 'react'
import {
  CheckCircle2,
  AlertTriangle,
  XCircle,
  HelpCircle,
  Tag,
  Info,
} from 'lucide-react'
import type { FeaturePerformanceScoreItem } from '../../types'
import { getScoreColorTokens } from '../../lib/scoring'

interface FeaturePerformanceCardProps {
  scores: FeaturePerformanceScoreItem[]
}

export const FeaturePerformanceCard: React.FC<FeaturePerformanceCardProps> = ({ scores }) => {
  const scorableFeatures = scores.filter((s) => s.is_scorable)
  const categoricalFeatures = scores.filter((s) => !s.is_scorable)

  const getStatusIcon = (status: string, color: string) => {
    switch (color) {
      case 'green':
        return <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" aria-hidden="true" />
      case 'amber':
        return <AlertTriangle className="w-3.5 h-3.5 text-amber-600 shrink-0" aria-hidden="true" />
      case 'red':
        return <XCircle className="w-3.5 h-3.5 text-rose-600 shrink-0" aria-hidden="true" />
      default:
        return <HelpCircle className="w-3.5 h-3.5 text-slate-400 shrink-0" aria-hidden="true" />
    }
  }

  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs space-y-5">
      {/* Header with Benchmark Definition */}
      <div className="pb-4 border-b border-slate-100">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h3 className="text-base font-bold text-slate-900 tracking-tight">
              Placement Readiness by Feature
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Normalized 0–100 benchmark scores assessing your inputs against institutional standards.
            </p>
          </div>

          {/* Color Legend (Accessible) */}
          <div className="flex items-center gap-2 text-[11px] font-semibold">
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
              <span className="w-2 h-2 rounded-full bg-emerald-500" />
              &ge;75 Strong
            </span>
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200">
              <span className="w-2 h-2 rounded-full bg-amber-500" />
              50–74 Moderate
            </span>
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-rose-50 text-rose-700 border border-rose-200">
              <span className="w-2 h-2 rounded-full bg-rose-500" />
              &lt;50 Needs Imp.
            </span>
          </div>
        </div>

        {/* Notice on Distinction from ML Prediction */}
        <div className="mt-3 p-2.5 rounded-xl bg-slate-50 border border-slate-200/70 text-[11px] text-slate-600 flex items-start gap-2">
          <Info className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
          <span>
            <strong>Note:</strong> Feature performance scores represent your personal preparation against objective academic and industry criteria. They are separate from model SHAP contributions and overall probability.
          </span>
        </div>
      </div>

      {/* Feature Progress Bars Grid */}
      <div className="space-y-4">
        {scorableFeatures.map((item, idx) => {
          const tokens = getScoreColorTokens(item.color)
          const hasScore = item.score !== null && item.score !== undefined

          return (
            <div
              key={idx}
              className={`p-3.5 rounded-xl border ${tokens.border} ${tokens.bg} transition-all duration-200`}
            >
              {/* Row Header: Label, Input, Status */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2">
                <div className="min-w-0">
                  <div className="text-xs font-bold text-slate-900 truncate">
                    {item.label}
                  </div>
                  <div className="text-[11px] text-slate-500 flex items-center gap-2 mt-0.5">
                    <span>
                      Input:{' '}
                      <strong className="text-slate-800 font-mono">
                        {item.raw_display}
                      </strong>
                    </span>
                  </div>
                </div>

                {/* Score & Status Badge */}
                <div className="flex items-center gap-2 shrink-0">
                  {hasScore ? (
                    <span className="text-xs font-black font-mono text-slate-900">
                      Performance:{' '}
                      <span className={tokens.text}>{item.score?.toFixed(0)}/100</span>
                    </span>
                  ) : (
                    <span className="text-xs font-semibold text-slate-400 italic">
                      Performance: Not Scored
                    </span>
                  )}

                  <span
                    className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${tokens.badge}`}
                  >
                    {getStatusIcon(item.status, item.color)}
                    <span>{item.status}</span>
                  </span>
                </div>
              </div>

              {/* Horizontal Progress Bar */}
              <div className="mt-2">
                <div
                  className={`w-full ${tokens.barTrack} h-2.5 rounded-full overflow-hidden`}
                  role="progressbar"
                  aria-label={`${item.label} performance score`}
                  aria-valuenow={hasScore ? item.score! : 0}
                  aria-valuemin={0}
                  aria-valuemax={100}
                >
                  {hasScore ? (
                    <div
                      className={`h-2.5 rounded-full ${tokens.bar} transition-all duration-500`}
                      style={{ width: `${Math.max(4, Math.min(100, item.score!))}%` }}
                    />
                  ) : (
                    <div className="h-2.5 w-full bg-slate-200/50" />
                  )}
                </div>
              </div>

              {/* Contextual Plain-Language Explanation */}
              <p className="mt-2 text-[11px] text-slate-600 leading-relaxed">
                {item.explanation}
              </p>
            </div>
          )
        })}
      </div>

      {/* Categorical Non-Scored Attributes */}
      {categoricalFeatures.length > 0 && (
        <div className="pt-3 border-t border-slate-100">
          <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2.5 flex items-center gap-1.5">
            <Tag className="w-3.5 h-3.5 text-slate-400" />
            <span>Categorical Academic Attributes (Non-Scored)</span>
          </h4>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {categoricalFeatures.map((cat, i) => (
              <div
                key={i}
                className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs"
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="font-semibold text-slate-700">{cat.label}</span>
                  <span className="text-[10px] font-semibold uppercase px-2 py-0.5 rounded bg-slate-200 text-slate-600">
                    Categorical
                  </span>
                </div>
                <div className="font-bold text-slate-900 font-mono">{cat.raw_display}</div>
                <p className="text-[11px] text-slate-500 mt-1">{cat.explanation}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
