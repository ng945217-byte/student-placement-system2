import type { SVGProps } from 'react'
import { cn } from '../../lib/utils'

interface BrandSymbolProps extends SVGProps<SVGSVGElement> {
  size?: number | string
  className?: string
}

/**
 * CareerPath Original Vector Brand Mark
 * Combines:
 * 1. Graduation Mortarboard (Academic Achievement)
 * 2. Ascending Dynamic Career Arrow (Placement Progression & Growth)
 * 3. Structured Career Briefcase Base (Professional Opportunity & Industry Placement)
 */
export function BrandSymbol({ size = 36, className, ...props }: BrandSymbolProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 48 48"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={cn('shrink-0 select-none transition-transform duration-200', className)}
      aria-hidden="true"
      {...props}
    >
      <defs>
        {/* Deep Executive Navy Gradient */}
        <linearGradient id="cpNavyGrad" x1="4" y1="4" x2="44" y2="44" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#0f172a" />
          <stop offset="60%" stopColor="#1e293b" />
          <stop offset="100%" stopColor="#1e3a8a" />
        </linearGradient>

        {/* Dynamic Electric Blue Growth Gradient */}
        <linearGradient id="cpArrowGrad" x1="16" y1="36" x2="32" y2="10" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#2563eb" />
          <stop offset="50%" stopColor="#3b82f6" />
          <stop offset="100%" stopColor="#60a5fa" />
        </linearGradient>

        {/* Cap Rim Shimmer */}
        <linearGradient id="cpGoldAccent" x1="8" y1="14" x2="40" y2="14" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#38bdf8" />
          <stop offset="100%" stopColor="#818cf8" />
        </linearGradient>

        {/* Soft Shadow Filter for subtle premium lift */}
        <filter id="cpShadow" x="-10%" y="-10%" width="120%" height="120%">
          <feDropShadow dx="0" dy="1.5" stdDeviation="1.5" floodColor="#0f172a" floodOpacity="0.25" />
        </filter>
      </defs>

      {/* Protective Squircle Outer Container */}
      <rect
        x="2.5"
        y="2.5"
        width="43"
        height="43"
        rx="12"
        fill="url(#cpNavyGrad)"
        stroke="#334155"
        strokeWidth="1.2"
        className="drop-shadow-sm"
      />

      {/* Inner Accent Ring Glow */}
      <rect
        x="4"
        y="4"
        width="40"
        height="40"
        rx="10.5"
        fill="none"
        stroke="rgba(255, 255, 255, 0.08)"
        strokeWidth="1"
      />

      {/* 1. ACADEMIC MORTARBOARD CAP (Top Geometry) */}
      {/* Cap Diamond Surface */}
      <path
        d="M24 8.5L39 15.5L24 22.5L9 15.5L24 8.5Z"
        fill="#f8fafc"
        filter="url(#cpShadow)"
      />

      {/* Mortarboard Under-Bevel / Rim */}
      <path
        d="M14 18V23.5C14 26.5 18.5 28.5 24 28.5C29.5 28.5 34 26.5 34 23.5V18L24 22.5L14 18Z"
        fill="#cbd5e1"
        opacity="0.9"
      />

      {/* Cap Tassel with Golden/Cyan accent bead */}
      <path
        d="M34 16.5V25.5"
        stroke="url(#cpGoldAccent)"
        strokeWidth="1.8"
        strokeLinecap="round"
      />
      <circle cx="34" cy="26" r="1.5" fill="#38bdf8" />

      {/* 2. CAREER BRIEFCASE / PROFESSIONAL FOUNDATION (Bottom Tier) */}
      {/* Briefcase base shell */}
      <rect
        x="12"
        y="26"
        width="24"
        height="13.5"
        rx="3"
        fill="#0f172a"
        stroke="#3b82f6"
        strokeWidth="1.2"
      />

      {/* Briefcase handle arch */}
      <path
        d="M20 26V23C20 21.8954 20.8954 21 22 21H26C27.1046 21 28 21.8954 28 23V26"
        stroke="#94a3b8"
        strokeWidth="1.5"
        strokeLinecap="round"
        fill="none"
      />

      {/* 3. DYNAMIC UPWARD GROWTH ARROW (Placement Trajectory) */}
      {/* Ascending Chevron piercing through the briefcase upward */}
      <path
        d="M24 13L29 18H25.5V33H22.5V18H19L24 13Z"
        fill="url(#cpArrowGrad)"
        filter="url(#cpShadow)"
      />

      {/* High-Impact Success Star Accent (Apex of Placement) */}
      <circle cx="24" cy="11.5" r="1.2" fill="#ffffff" />
    </svg>
  )
}

interface BrandLogoProps {
  variant?: 'full' | 'horizontal' | 'symbol' | 'compact'
  size?: 'sm' | 'md' | 'lg' | 'xl'
  className?: string
  showTagline?: boolean
  light?: boolean
}

const sizeConfig = {
  sm: { icon: 30, text: 'text-sm', badge: 'text-[9px]', sub: 'text-[10px]' },
  md: { icon: 38, text: 'text-base', badge: 'text-[10px]', sub: 'text-[11px]' },
  lg: { icon: 44, text: 'text-lg', badge: 'text-[10px]', sub: 'text-xs' },
  xl: { icon: 54, text: 'text-2xl', badge: 'text-xs', sub: 'text-xs' },
}

export function BrandLogo({
  variant = 'full',
  size = 'md',
  className,
  showTagline = true,
  light = false,
}: BrandLogoProps) {
  const config = sizeConfig[size] || sizeConfig.md

  if (variant === 'symbol') {
    return <BrandSymbol size={config.icon} className={className} />
  }

  return (
    <div className={cn('flex items-center gap-3 select-none group', className)}>
      {/* Symbol with micro-interaction hover effect */}
      <div className="relative shrink-0">
        <BrandSymbol
          size={config.icon}
          className="transition-transform duration-200 group-hover:scale-105 group-hover:-translate-y-0.5"
        />
        {/* Pulsing engine indicator */}
        <span className="absolute -bottom-0.5 -right-0.5 flex h-2.5 w-2.5">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
          <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500 ring-2 ring-white" />
        </span>
      </div>

      {/* Typography Lockup */}
      <div className="min-w-0 flex flex-col justify-center">
        <div className="flex items-center gap-2">
          <span
            className={cn(
              'font-extrabold tracking-tight leading-tight transition-colors duration-150',
              config.text,
              light ? 'text-white' : 'text-slate-900 group-hover:text-blue-950'
            )}
          >
            CareerPath
          </span>
          <span
            className={cn(
              'font-bold uppercase tracking-wider px-1.5 py-0.5 rounded-md bg-gradient-to-r from-blue-600 via-indigo-600 to-slate-900 text-white shadow-2xs group-hover:brightness-105 transition-all',
              config.badge
            )}
          >
            Placement AI
          </span>
        </div>

        {showTagline && (
          <p
            className={cn(
              'font-medium truncate tracking-tight transition-colors duration-150 mt-0.5',
              config.sub,
              light ? 'text-slate-300' : 'text-slate-500 group-hover:text-slate-700'
            )}
          >
            Student Placement Prediction System
          </p>
        )}
      </div>
    </div>
  )
}
