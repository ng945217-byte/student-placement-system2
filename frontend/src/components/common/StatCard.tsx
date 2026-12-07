import type { LucideIcon } from 'lucide-react'
import { ArrowUpRight, ArrowDownRight } from 'lucide-react'

interface StatCardProps {
  title: string
  value: string | number
  subtitle?: string
  icon: LucideIcon
  trend?: {
    value: string
    isPositive: boolean
  }
  badge?: string
  color?: 'navy' | 'emerald' | 'blue' | 'amber' | 'purple' | 'default'
  onClick?: () => void
  interactive?: boolean
}

const colorVariants: Record<string, { bg: string; text: string; glow: string; ring: string }> = {
  navy: {
    bg: 'bg-gradient-to-tr from-slate-900 to-slate-800 text-white shadow-xs',
    text: 'text-white',
    glow: 'from-slate-900/10 to-indigo-500/0',
    ring: 'ring-slate-900/5',
  },
  emerald: {
    bg: 'bg-emerald-50 text-emerald-600 border border-emerald-100',
    text: 'text-emerald-600',
    glow: 'from-emerald-500/10 to-teal-500/0',
    ring: 'ring-emerald-500/10',
  },
  blue: {
    bg: 'bg-blue-50 text-blue-600 border border-blue-100',
    text: 'text-blue-600',
    glow: 'from-blue-500/10 to-cyan-500/0',
    ring: 'ring-blue-500/10',
  },
  amber: {
    bg: 'bg-amber-50 text-amber-600 border border-amber-100',
    text: 'text-amber-600',
    glow: 'from-amber-500/10 to-orange-500/0',
    ring: 'ring-amber-500/10',
  },
  purple: {
    bg: 'bg-purple-50 text-purple-600 border border-purple-100',
    text: 'text-purple-600',
    glow: 'from-purple-500/10 to-pink-500/0',
    ring: 'ring-purple-500/10',
  },
  default: {
    bg: 'bg-slate-100 text-slate-700 border border-slate-200/80',
    text: 'text-slate-700',
    glow: 'from-slate-500/5 to-transparent',
    ring: 'ring-slate-200/50',
  },
}

export function StatCard({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  badge,
  color = 'navy',
  onClick,
  interactive = false,
}: StatCardProps) {
  const variant = colorVariants[color] || colorVariants.navy
  const isClickable = !!onClick || interactive

  return (
    <div
      role={onClick ? 'button' : undefined}
      tabIndex={onClick ? 0 : undefined}
      onClick={onClick}
      onKeyDown={
        onClick
          ? (e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault()
                onClick()
              }
            }
          : undefined
      }
      className={`group relative overflow-hidden bg-white/95 rounded-2xl border border-slate-200/80 p-5 shadow-xs transition-all duration-200 select-none ${
        isClickable
          ? 'card-lift-interactive cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:ring-offset-2'
          : 'card-lift'
      }`}
    >
      {/* Subtle decorative background glow */}
      <div
        className={`pointer-events-none absolute -right-6 -top-6 w-24 h-24 rounded-full bg-gradient-to-br ${variant.glow} blur-xl group-hover:scale-125 transition-transform duration-300 opacity-60`}
      />

      <div className="flex items-center justify-between mb-3 relative z-10">
        <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 group-hover:text-slate-800 transition-colors duration-150">
          {title}
        </span>
        <div
          className={`w-10 h-10 rounded-xl flex items-center justify-center transition-all duration-200 ease-out group-hover:scale-105 group-hover:translate-x-0.5 ring-2 ${variant.ring} ${variant.bg}`}
        >
          <Icon className="w-5 h-5 transition-transform duration-200 ease-out group-hover:scale-105" />
        </div>
      </div>

      <div className="flex items-baseline justify-between gap-2 relative z-10">
        <div className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight group-hover:text-blue-950 transition-colors duration-150">
          {value}
        </div>
        {badge && (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold bg-slate-100 text-slate-700 border border-slate-200 shadow-2xs group-hover:bg-slate-200/90 transition-colors duration-150">
            {badge}
          </span>
        )}
      </div>

      {(subtitle || trend) && (
        <div className="mt-3 flex items-center gap-2 text-xs text-slate-500 relative z-10">
          {trend && (
            <span
              className={`inline-flex items-center font-semibold px-1.5 py-0.5 rounded-md text-[11px] transition-transform duration-150 group-hover:scale-105 ${
                trend.isPositive
                  ? 'bg-emerald-50 text-emerald-700 border border-emerald-200/60'
                  : 'bg-rose-50 text-rose-700 border border-rose-200/60'
              }`}
            >
              {trend.isPositive ? (
                <ArrowUpRight className="w-3 h-3 mr-0.5 stroke-[2.5]" />
              ) : (
                <ArrowDownRight className="w-3 h-3 mr-0.5 stroke-[2.5]" />
              )}
              {trend.value}
            </span>
          )}
          {subtitle && <span className="truncate text-[11px] text-slate-500">{subtitle}</span>}
        </div>
      )}
    </div>
  )
}
