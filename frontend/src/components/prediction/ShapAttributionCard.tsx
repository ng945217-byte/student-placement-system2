import React from 'react'
import {
  Sparkles,
  ArrowUpRight,
  ArrowDownRight,
  Minus,
  Info,
} from 'lucide-react'
import type { ShapContributionItem } from '../../types'

interface ShapAttributionCardProps {
  contributions: ShapContributionItem[]
  explanationStatus?: string
  modelName?: string
  modelVersion?: string
}

export const ShapAttributionCard: React.FC<ShapAttributionCardProps> = ({
  contributions,
  explanationStatus = 'available',
  modelName = 'Classifier',
  modelVersion = 'production-active',
}) => {
  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs space-y-5">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2">
            <Sparkles className="w-4.5 h-4.5 text-blue-600" />
            <h3 className="text-base font-bold text-slate-900 tracking-tight">
              How These Factors Influence Your Prediction
            </h3>
          </div>
          <p className="text-xs text-slate-500 mt-0.5">
            SHAP (Shapley Additive exPlanations) attributions quantify marginal influence on the model outcome relative to the cohort baseline.
          </p>
        </div>
        <div className="text-right">
          <span className="text-[11px] font-mono font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-600">
            {modelName} ({modelVersion})
          </span>
        </div>
      </div>

      {/* Methodology Context Callout */}
      <div className="p-3 rounded-xl bg-blue-50/70 border border-blue-200/80 text-[11px] text-blue-900 leading-relaxed space-y-1">
        <div className="flex items-center gap-1.5 font-bold text-blue-950">
          <Info className="w-4 h-4 text-blue-600 shrink-0" />
          <span>Understanding SHAP Contributions vs. Feature Readiness:</span>
        </div>
        <p className="text-blue-800/90">
          Positive values (<strong className="text-emerald-700">+</strong>) push your placement probability higher than the cohort average. Negative values (<strong className="text-rose-700">&minus;</strong>) exert downward pressure. A high personal readiness score may have a modest or negative SHAP value if the competing applicant pool has an even higher standard in that category.
        </p>
      </div>

      {/* SHAP Factors List */}
      {contributions && contributions.length > 0 ? (
        <div className="space-y-3">
          {contributions.map((item, idx) => {
            const isPositive = item.contribution > 0.0001
            const isNegative = item.contribution < -0.0001
            const absImpact = Math.min(100, Math.abs(item.contribution) * 350)

            return (
              <div
                key={idx}
                className="p-3.5 rounded-xl border border-slate-200/80 bg-slate-50/60 hover:bg-slate-50 transition-colors"
              >
                {/* Row 1: Feature Title, Input, SHAP Value */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2">
                  <div className="min-w-0">
                    <span className="font-bold text-xs text-slate-900">
                      {item.label || item.feature}
                    </span>
                    {item.value !== undefined && item.value !== null && (
                      <span className="text-[11px] text-slate-500 ml-2 font-mono">
                        (Input: {String(item.value)})
                      </span>
                    )}
                  </div>

                  <div className="flex items-center gap-2 shrink-0">
                    {/* Performance score chip if available */}
                    {item.feature_score !== undefined && item.feature_score !== null && (
                      <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-slate-200/80 text-slate-700">
                        Score: {item.feature_score.toFixed(0)}/100
                      </span>
                    )}

                    {/* Directional Status Badge */}
                    <span
                      className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${
                        isPositive
                          ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                          : isNegative
                          ? 'bg-rose-50 text-rose-800 border-rose-200'
                          : 'bg-slate-100 text-slate-700 border-slate-200'
                      }`}
                    >
                      {isPositive ? (
                        <ArrowUpRight className="w-3.5 h-3.5 text-emerald-600" />
                      ) : isNegative ? (
                        <ArrowDownRight className="w-3.5 h-3.5 text-rose-600" />
                      ) : (
                        <Minus className="w-3.5 h-3.5 text-slate-400" />
                      )}
                      <span>
                        {isPositive
                          ? 'Pushes Higher'
                          : isNegative
                          ? 'Pushes Lower'
                          : 'Neutral'}
                      </span>
                    </span>

                    {/* Numerical SHAP Contribution */}
                    <span
                      className={`font-mono font-black text-xs min-w-[70px] text-right ${
                        isPositive
                          ? 'text-emerald-700'
                          : isNegative
                          ? 'text-rose-700'
                          : 'text-slate-600'
                      }`}
                    >
                      {isPositive
                        ? `+${item.contribution.toFixed(4)}`
                        : item.contribution.toFixed(4)}
                    </span>
                  </div>
                </div>

                {/* Magnitude Progress Bar */}
                <div className="w-full bg-slate-200/70 h-1.5 rounded-full overflow-hidden">
                  <div
                    className={`h-1.5 rounded-full transition-all duration-500 ${
                      isPositive
                        ? 'bg-emerald-500'
                        : isNegative
                        ? 'bg-rose-500'
                        : 'bg-slate-400'
                    }`}
                    style={{ width: `${Math.max(6, absImpact)}%` }}
                  />
                </div>

                {/* Contextual Plain-Language Explanation */}
                <p className="mt-2 text-[11px] text-slate-600 leading-relaxed">
                  {item.explanation ||
                    (isPositive
                      ? `This factor increases predicted placement likelihood relative to the historical cohort average.`
                      : isNegative
                      ? `This factor exerts negative pressure on placement probability relative to the historical cohort average.`
                      : `This factor has minimal marginal impact on the classification outcome.`)}
                </p>
              </div>
            )
          })}
        </div>
      ) : (
        <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-500 italic text-center">
          {explanationStatus === 'unavailable'
            ? 'SHAP factor attributions are temporarily unavailable for this model checkpoint.'
            : 'No individual SHAP contributions logged.'}
        </div>
      )}
    </div>
  )
}
