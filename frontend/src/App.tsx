import type { ReactNode } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthContext, useAuth } from './store/authStore'
import { useAuthProvider } from './hooks/useAuth'
import { AppLayout } from './components/layout/AppLayout'
import { ErrorBoundary } from './components/common/ErrorBoundary'

// Public Pages
import LandingPage from './pages/public/LandingPage'
import LoginPage from './pages/public/LoginPage'
import RegisterPage from './pages/public/RegisterPage'
import UnauthorizedPage from './pages/public/UnauthorizedPage'
import NotFoundPage from './pages/public/NotFoundPage'

// Student Pages
import StudentDashboardPage from './pages/student/DashboardPage'
import ProfilePage from './pages/student/ProfilePage'
import AcademicsPage from './pages/student/AcademicsPage'
import SkillsPage from './pages/student/SkillsPage'
import ProjectsPage from './pages/student/ProjectsPage'
import ActivitiesPage from './pages/student/ActivitiesPage'
import PredictionPage from './pages/student/PredictionPage'
import HistoryPage from './pages/student/HistoryPage'
import StudentSettingsPage from './pages/student/SettingsPage'

// Admin Pages
import AdminDashboardPage from './pages/admin/AdminDashboardPage'
import StudentManagementPage from './pages/admin/StudentManagementPage'
import StudentDetailPage from './pages/admin/StudentDetailPage'
import PredictionsPage from './pages/admin/PredictionsPage'
import AnalyticsPage from './pages/admin/AnalyticsPage'
import DatasetManagementPage from './pages/admin/DatasetManagementPage'
import ModelPerformancePage from './pages/admin/ModelPerformancePage'
import AdminSettingsPage from './pages/admin/SettingsPage'

function ProtectedRoute({
  children,
  requiredRole,
}: {
  children: ReactNode
  requiredRole?: 'student' | 'admin'
}) {
  const auth = useAuth()

  if (auth.isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <div className="flex flex-col items-center gap-3">
          <div className="w-8 h-8 border-4 border-navy-700 border-t-transparent rounded-full animate-spin"></div>
          <span className="text-sm font-medium text-slate-600">Verifying session...</span>
        </div>
      </div>
    )
  }

  if (!auth.isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  if (requiredRole) {
    const isAuthorized =
      requiredRole === 'admin'
        ? auth.user?.role === 'admin' || auth.user?.role === 'tpo'
        : auth.user?.role === requiredRole

    if (!isAuthorized) {
      return <Navigate to="/unauthorized" replace />
    }
  }

  return <>{children}</>
}

function App() {
  const authState = useAuthProvider()

  return (
    <ErrorBoundary>
      <AuthContext.Provider value={authState}>
        <BrowserRouter>
          <Routes>
          {/* Public Routes */}
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/unauthorized" element={<UnauthorizedPage />} />

          {/* Legacy / Direct convenience redirects */}
          <Route path="/dashboard" element={<Navigate to="/student/dashboard" replace />} />
          <Route path="/admin" element={<Navigate to="/admin/dashboard" replace />} />

          {/* Protected Application Workspace */}
          <Route element={<AppLayout />}>
            {/* Student Protected Routes */}
            <Route
              path="/student/dashboard"
              element={
                <ProtectedRoute requiredRole="student">
                  <StudentDashboardPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/profile"
              element={
                <ProtectedRoute requiredRole="student">
                  <ProfilePage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/academics"
              element={
                <ProtectedRoute requiredRole="student">
                  <AcademicsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/skills"
              element={
                <ProtectedRoute requiredRole="student">
                  <SkillsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/projects"
              element={
                <ProtectedRoute requiredRole="student">
                  <ProjectsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/activities"
              element={
                <ProtectedRoute requiredRole="student">
                  <ActivitiesPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/prediction"
              element={
                <ProtectedRoute requiredRole="student">
                  <PredictionPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/history"
              element={
                <ProtectedRoute requiredRole="student">
                  <HistoryPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/settings"
              element={
                <ProtectedRoute requiredRole="student">
                  <StudentSettingsPage />
                </ProtectedRoute>
              }
            />

            {/* Admin Protected Routes */}
            <Route
              path="/admin/dashboard"
              element={
                <ProtectedRoute requiredRole="admin">
                  <AdminDashboardPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/students"
              element={
                <ProtectedRoute requiredRole="admin">
                  <StudentManagementPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/students/:id"
              element={
                <ProtectedRoute requiredRole="admin">
                  <StudentDetailPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/predictions"
              element={
                <ProtectedRoute requiredRole="admin">
                  <PredictionsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/analytics"
              element={
                <ProtectedRoute requiredRole="admin">
                  <AnalyticsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/dataset"
              element={
                <ProtectedRoute requiredRole="admin">
                  <DatasetManagementPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/model-performance"
              element={
                <ProtectedRoute requiredRole="admin">
                  <ModelPerformancePage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/settings"
              element={
                <ProtectedRoute requiredRole="admin">
                  <AdminSettingsPage />
                </ProtectedRoute>
              }
            />
          </Route>

          {/* 404 Not Found Catch-All */}
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </BrowserRouter>
    </AuthContext.Provider>
  </ErrorBoundary>
  )
}

export default App
