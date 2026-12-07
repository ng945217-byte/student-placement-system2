import { Info, Sparkles } from 'lucide-react'

interface PhaseNoticeBannerProps {
  moduleName?: string
  featureMessage?: string
}

export function PhaseNoticeBanner({
  moduleName = 'Phase 1 Architecture Prototype',
  featureMessage = 'All views display representative baseline mock data. Authentication, real SQLite persistence, and XGBoost/SHAP inference pipelines are scheduled for Phase 2 and Phase 3.',
}: PhaseNoticeBannerProps) {
  return (
    <div className="mb-6 rounded-lg border border-blue-200/80 bg-blue-50/50 p-3.5 text-xs text-blue-900 shadow-2xs">
      <div className="flex items-start gap-2.5">
        <Info className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-0.5 font-semibold text-blue-950">
            <span>{moduleName}</span>
            <span className="inline-flex items-center px-1.5 py-0.2 rounded text-[10px] font-bold bg-blue-100 text-blue-800">
              <Sparkles className="w-2.5 h-2.5 mr-1 text-blue-600" />
              UI Foundation Phase
            </span>
          </div>
          <p className="text-blue-800/90 leading-relaxed">{featureMessage}</p>
        </div>
      </div>
    </div>
  )
}
