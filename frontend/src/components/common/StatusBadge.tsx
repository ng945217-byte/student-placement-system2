interface StatusBadgeProps {
  status: string
  size?: 'sm' | 'md'
  showPulse?: boolean
}

export function StatusBadge({ status, size = 'md', showPulse = true }: StatusBadgeProps) {
  const normalized = status.toLowerCase()

  let colorClasses = 'bg-slate-50 text-slate-700 border-slate-200'
  let dotColor = 'bg-slate-400'
  let pulseColor = 'bg-slate-400/40'

  if (normalized.includes('placed') && !normalized.includes('not')) {
    colorClasses = 'bg-emerald-50 text-emerald-800 border-emerald-200/80 shadow-2xs'
    dotColor = 'bg-emerald-500'
    pulseColor = 'bg-emerald-400'
  } else if (normalized.includes('not placed')) {
    colorClasses = 'bg-rose-50 text-rose-800 border-rose-200/80 shadow-2xs'
    dotColor = 'bg-rose-500'
    pulseColor = 'bg-rose-400'
  } else if (normalized.includes('eligible') || normalized.includes('ready') || normalized.includes('verified')) {
    colorClasses = 'bg-blue-50 text-blue-800 border-blue-200/80 shadow-2xs'
    dotColor = 'bg-blue-600'
    pulseColor = 'bg-blue-400'
  } else if (normalized.includes('process') || normalized.includes('pending') || normalized.includes('review')) {
    colorClasses = 'bg-amber-50 text-amber-800 border-amber-200/80 shadow-2xs'
    dotColor = 'bg-amber-500'
    pulseColor = 'bg-amber-400'
  } else if (normalized.includes('champion') || normalized.includes('production') || normalized.includes('active')) {
    colorClasses = 'bg-indigo-50 text-indigo-800 border-indigo-200/80 shadow-2xs'
    dotColor = 'bg-indigo-600'
    pulseColor = 'bg-indigo-400'
  }

  const sizeClasses = size === 'sm' ? 'px-2 py-0.5 text-[11px]' : 'px-2.5 py-1 text-xs'

  return (
    <span
      className={`inline-flex items-center font-semibold rounded-full border transition-all duration-200 ${sizeClasses} ${colorClasses}`}
    >
      <span className="relative flex h-2 w-2 mr-1.5">
        {showPulse && (
          <span
            className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${pulseColor}`}
          />
        )}
        <span className={`relative inline-flex rounded-full h-2 w-2 ${dotColor}`} />
      </span>
      {status}
    </span>
  )
}
