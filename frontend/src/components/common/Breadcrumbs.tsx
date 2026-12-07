import { Link, useLocation } from 'react-router-dom'
import { ChevronRight, Home } from 'lucide-react'

export function Breadcrumbs() {
  const location = useLocation()
  const pathnames = location.pathname.split('/').filter(Boolean)

  if (pathnames.length === 0) return null

  const formatSegment = (str: string) => {
    return str
      .replace(/-/g, ' ')
      .replace(/\b\w/g, (char) => char.toUpperCase())
  }

  return (
    <nav aria-label="Breadcrumb" className="flex items-center space-x-2 text-xs text-slate-500 mb-4 select-none">
      <Link
        to="/"
        className="flex items-center gap-1 text-slate-500 hover:text-slate-900 transition-colors duration-150 p-1 rounded-md hover:bg-slate-100/80 focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
      >
        <Home className="w-3.5 h-3.5" />
        <span className="sr-only">Home</span>
      </Link>

      {pathnames.map((segment, index) => {
        const routeTo = `/${pathnames.slice(0, index + 1).join('/')}`
        const isLast = index === pathnames.length - 1

        return (
          <div key={routeTo} className="flex items-center space-x-2">
            <ChevronRight className="w-3 h-3 text-slate-400" />
            {isLast ? (
              <span className="font-semibold text-slate-800" aria-current="page">
                {formatSegment(segment)}
              </span>
            ) : (
              <Link
                to={routeTo}
                className="hover:text-slate-900 transition-colors duration-150 px-1 py-0.5 rounded hover:bg-slate-100/80 focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
              >
                {formatSegment(segment)}
              </Link>
            )}
          </div>
        )
      })}
    </nav>
  )
}
