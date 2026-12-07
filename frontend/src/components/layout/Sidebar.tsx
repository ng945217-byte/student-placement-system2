import { useEffect } from 'react'
import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  User,
  GraduationCap,
  Code2,
  FolderGit2,
  Award,
  Sparkles,
  History,
  Settings,
  Users,
  LineChart,
  BarChart3,
  Database,
  Cpu,
  X,
  ChevronLeft,
  ChevronRight,
  type LucideIcon,
} from 'lucide-react'
import { useAuth } from '../../store/authStore'
import { cn } from '../../lib/utils'
import { BrandSymbol } from '../common/BrandLogo'

interface SidebarProps {
  isOpen?: boolean
  onClose?: () => void
  isCollapsed?: boolean
  onToggleCollapse?: () => void
}

interface NavItem {
  to: string
  icon: LucideIcon
  label: string
  badge?: string
  badgeColor?: string
}

const studentNavItems: { section: string; items: NavItem[] }[] = [
  {
    section: 'Workspace',
    items: [
      { to: '/student/dashboard', icon: LayoutDashboard, label: 'Overview Dashboard' },
      { to: '/student/profile', icon: User, label: 'Personal Profile' },
      { to: '/student/academics', icon: GraduationCap, label: 'Academic Records' },
      { to: '/student/skills', icon: Code2, label: 'Technical Skills' },
      { to: '/student/projects', icon: FolderGit2, label: 'Project Portfolio' },
      { to: '/student/activities', icon: Award, label: 'Internships & Drives' },
    ],
  },
  {
    section: 'AI Inference',
    items: [
      { to: '/student/prediction', icon: Sparkles, label: 'Placement Prediction', badge: 'Live ML', badgeColor: 'bg-blue-100 text-blue-700' },
      { to: '/student/history', icon: History, label: 'Prediction History' },
    ],
  },
  {
    section: 'Account',
    items: [
      { to: '/student/settings', icon: Settings, label: 'Account Settings' },
    ],
  },
]

const adminNavItems: { section: string; items: NavItem[] }[] = [
  {
    section: 'Governance',
    items: [
      { to: '/admin/dashboard', icon: LayoutDashboard, label: 'Executive Dashboard' },
      { to: '/admin/students', icon: Users, label: 'Student Directory' },
      { to: '/admin/analytics', icon: BarChart3, label: 'Placement Analytics' },
    ],
  },
  {
    section: 'AI Model Management',
    items: [
      { to: '/admin/predictions', icon: LineChart, label: 'Prediction Audit' },
      { to: '/admin/dataset', icon: Database, label: 'Dataset Management' },
      { to: '/admin/model-performance', icon: Cpu, label: 'Model Evaluation', badge: 'SHAP', badgeColor: 'bg-indigo-100 text-indigo-700' },
    ],
  },
  {
    section: 'Settings',
    items: [
      { to: '/admin/settings', icon: Settings, label: 'Placement Cycle Rules' },
    ],
  },
]

export function Sidebar({
  isOpen = false,
  onClose,
  isCollapsed = false,
  onToggleCollapse,
}: SidebarProps) {
  const { user } = useAuth()
  const isAdmin = user?.role === 'admin' || user?.role === 'tpo'
  const sections = isAdmin ? adminNavItems : studentNavItems
  const roleTitle = isAdmin ? 'TPO Institutional Portal' : 'Student Career Workspace'

  // Lock body scroll and register ESC key when mobile drawer is open
  useEffect(() => {
    if (!isOpen) return

    const originalOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && onClose) {
        onClose()
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => {
      document.body.style.overflow = originalOverflow
      window.removeEventListener('keydown', handleKeyDown)
    }
  }, [isOpen, onClose])

  const renderSidebarContent = (collapsed = false, isMobile = false) => (
    <div className="flex flex-col h-full bg-white border-r border-slate-200/80 shadow-xs select-none">
      {/* Header bar */}
      <div className={cn(
        "py-3.5 border-b border-slate-100 flex items-center justify-between bg-slate-50/70 flex-shrink-0 transition-all duration-200",
        collapsed ? "px-3 justify-center" : "px-4"
      )}>
        <div className="flex items-center gap-3 min-w-0">
          <BrandSymbol size={collapsed ? 32 : 36} className="shrink-0" />
          {!collapsed && (
            <div className="min-w-0">
              <div className="flex items-center gap-1.5">
                <span className="text-xs font-black text-slate-900 tracking-tight leading-none">CareerPath</span>
                <span className="text-[9px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded-sm bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-2xs">
                  AI
                </span>
              </div>
              <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider truncate mt-1">
                {roleTitle}
              </p>
            </div>
          )}
        </div>

        {/* Desktop Collapse Button */}
        {!isMobile && onToggleCollapse && (
          <button
            type="button"
            onClick={onToggleCollapse}
            title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            className={cn(
              "hidden lg:inline-flex items-center justify-center w-8 h-8 rounded-lg text-slate-400 hover:text-slate-900 hover:bg-slate-200/70 transition-all duration-200 active:scale-95 focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none",
              collapsed && "mt-1"
            )}
          >
            {collapsed ? <ChevronRight className="w-5 h-5" /> : <ChevronLeft className="w-5 h-5" />}
          </button>
        )}

        {/* Mobile Close Button */}
        {isMobile && onClose && (
          <button
            type="button"
            onClick={onClose}
            className="w-8 h-8 flex items-center justify-center rounded-lg text-slate-400 hover:text-slate-900 hover:bg-slate-100 transition-all duration-200 active:scale-95 focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
            aria-label="Close sidebar"
          >
            <X className="w-5 h-5" />
          </button>
        )}
      </div>

      {/* Navigation List - Independently Scrollable */}
      <nav
        className={cn(
          "flex-1 min-h-0 overflow-y-auto overflow-x-hidden overscroll-contain py-4 space-y-6 focus:outline-none",
          collapsed ? "px-2" : "px-3"
        )}
      >
        {sections.map((section) => (
          <div key={section.section} className="space-y-1.5">
            {!collapsed ? (
              <div className="px-3 pb-1 text-[10px] font-bold uppercase tracking-wider text-slate-400">
                {section.section}
              </div>
            ) : (
              <div className="h-2 flex items-center justify-center">
                <span className="w-5 h-0.5 bg-slate-200 rounded-full" />
              </div>
            )}

            {section.items.map(({ to, icon: Icon, label, badge, badgeColor }) => (
              <NavLink
                key={to}
                to={to}
                onClick={onClose}
                title={collapsed ? label : undefined}
                className={({ isActive }) =>
                  cn(
                    'group relative flex items-center rounded-xl text-xs font-semibold transition-all duration-200 outline-none focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:ring-offset-1 select-none',
                    collapsed ? 'justify-center p-2.5' : 'justify-between px-3 py-2.5',
                    isActive
                      ? 'bg-slate-900 text-white shadow-xs'
                      : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100/90 active:scale-[0.98]'
                  )
                }
              >
                {({ isActive }) => (
                  <>
                    <div className={cn("flex items-center gap-3.5", collapsed ? "justify-center" : "min-w-0")}>
                      {/* Icon container with comfortable hit box and prominent 22-24px icon */}
                      <div
                        className={cn(
                          'w-9.5 h-9.5 rounded-xl flex items-center justify-center transition-all duration-200 ease-out flex-shrink-0',
                          isActive
                            ? 'bg-white/15 text-white shadow-2xs'
                            : 'bg-slate-100/80 text-slate-600 group-hover:bg-blue-50 group-hover:text-blue-900 group-hover:shadow-xs'
                        )}
                      >
                        <Icon
                          className={cn(
                            "w-[22px] h-[22px] transition-all duration-200 ease-out",
                            !isActive && "group-hover:scale-[1.14] group-hover:-translate-y-0.5 group-hover:text-blue-900"
                          )}
                          strokeWidth={1.85}
                        />
                      </div>
                      {!collapsed && (
                        <span className="truncate transition-colors duration-150 group-hover:text-slate-900 text-[13px] font-semibold">
                          {label}
                        </span>
                      )}
                    </div>

                    {!collapsed && badge && (
                      <span
                        className={cn(
                          'text-[10px] font-bold px-1.5 py-0.5 rounded-md transition-all duration-150 flex-shrink-0',
                          isActive
                            ? 'bg-white/20 text-white'
                            : badgeColor || 'bg-slate-100 text-slate-600 group-hover:bg-slate-200/80'
                        )}
                      >
                        {badge}
                      </span>
                    )}
                  </>
                )}
              </NavLink>
            ))}
          </div>
        ))}
      </nav>

      {/* Sidebar Footer Status Indicator */}
      <div className={cn(
        "border-t border-slate-100 bg-slate-50/70 flex-shrink-0 transition-all duration-200",
        collapsed ? "p-2.5 text-center" : "p-3.5"
      )}>
        {!collapsed ? (
          <div className="flex items-center justify-between text-[11px] font-medium text-slate-600 bg-white p-2.5 rounded-xl border border-slate-200/80 shadow-2xs">
            <div className="flex items-center gap-2.5 min-w-0">
              <span className="relative flex h-2.5 w-2.5 flex-shrink-0">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
                <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500" />
              </span>
              <span className="text-[11px] font-bold text-slate-800 truncate">CareerPath ML Engine</span>
            </div>
            <span className="text-[10px] font-semibold text-slate-500 bg-slate-100 px-1.5 py-0.5 rounded flex-shrink-0">
              Active v1.0
            </span>
          </div>
        ) : (
          <div className="flex justify-center py-1">
            <span
              title="CareerPath ML Engine • Active v1.0"
              className="relative flex h-3 w-3"
            >
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
              <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500 ring-2 ring-white" />
            </span>
          </div>
        )}
      </div>
    </div>
  )

  return (
    <>
      {/* Desktop Persistent Sidebar */}
      <aside
        className={cn(
          "hidden lg:flex flex-col h-full flex-shrink-0 min-h-0 overflow-hidden border-r border-slate-200/80 bg-white transition-[width] duration-200 ease-in-out",
          isCollapsed ? "w-[76px]" : "w-[272px]"
        )}
      >
        {renderSidebarContent(isCollapsed, false)}
      </aside>

      {/* Mobile Drawer with Backdrop */}
      {isOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex overscroll-contain">
          <div
            className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs transition-opacity duration-200"
            onClick={onClose}
            aria-hidden="true"
          />
          <div className="relative w-76 max-w-[85vw] h-full shadow-2xl z-10 animate-in slide-in-from-left duration-200 min-h-0 flex flex-col overscroll-contain">
            {renderSidebarContent(false, true)}
          </div>
        </div>
      )}
    </>
  )
}

