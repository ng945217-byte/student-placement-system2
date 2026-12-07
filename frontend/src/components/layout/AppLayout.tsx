import { useState, useEffect, useRef } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import { Navbar } from './Navbar'
import { Sidebar } from './Sidebar'
import { Breadcrumbs } from '../common/Breadcrumbs'

export function AppLayout() {
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState(false)
  const [isDesktopCollapsed, setIsDesktopCollapsed] = useState(() => {
    try {
      return localStorage.getItem('sidebar_collapsed') === 'true'
    } catch {
      return false
    }
  })

  const mainScrollRef = useRef<HTMLElement | null>(null)
  const location = useLocation()

  // Reset main pane scroll and window scroll to top on route change
  useEffect(() => {
    if (mainScrollRef.current) {
      mainScrollRef.current.scrollTo({ top: 0, behavior: 'instant' })
    }
    // Ensure document window stays strictly anchored at top-left
    window.scrollTo({ top: 0, left: 0, behavior: 'instant' })
    // Automatically close mobile sidebar on navigation
    setIsMobileSidebarOpen(false)
  }, [location.pathname])

  const toggleDesktopCollapse = () => {
    setIsDesktopCollapsed((prev) => {
      const next = !prev
      try {
        localStorage.setItem('sidebar_collapsed', String(next))
      } catch {
        // ignore
      }
      return next
    })
  }

  return (
    <div
      id="dashboard-viewport-shell"
      className="dashboard-shell w-full overflow-hidden bg-slate-50 flex flex-col font-sans antialiased text-slate-800 selection:bg-blue-100 selection:text-blue-900"
    >
      {/* Pinned Top Navbar - Stationary, prevents overscroll chaining */}
      <div className="flex-shrink-0 z-40 w-full overscroll-none select-none">
        <Navbar
          onToggleSidebar={() => setIsMobileSidebarOpen((prev) => !prev)}
          isSidebarOpen={isMobileSidebarOpen}
        />
      </div>

      {/* Main Viewport Split: Sidebar + Main Content (Constrained Flex Split) */}
      <div className="flex flex-1 min-h-0 min-w-0 overflow-hidden relative overscroll-none">
        {/* Stationary Sidebar Frame with Independently Scrolled Nav */}
        <Sidebar
          isOpen={isMobileSidebarOpen}
          onClose={() => setIsMobileSidebarOpen(false)}
          isCollapsed={isDesktopCollapsed}
          onToggleCollapse={toggleDesktopCollapse}
        />

        {/* Independently Scrolled Main Content Area */}
        <main
          ref={mainScrollRef}
          id="main-content-scroll"
          tabIndex={-1}
          className="flex-1 min-w-0 min-h-0 h-full overflow-y-auto overflow-x-hidden overscroll-contain focus:outline-none bg-slate-50"
        >
          <div className="p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto w-full pb-16 min-w-0">
            <Breadcrumbs />
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  )
}
