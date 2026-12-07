import { Link } from 'react-router-dom'
import {
  ShieldCheck,
  Brain,
  BarChart,
  ArrowRight,
  Database,
  Cpu,
  Sparkles,
} from 'lucide-react'
import { BrandLogo } from '../../components/common/BrandLogo'

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white text-slate-800 flex flex-col font-sans antialiased selection:bg-blue-100 selection:text-blue-900">
      {/* Top Banner Notice */}
      <div className="bg-slate-900 text-slate-200 px-4 py-2.5 text-center text-xs font-medium flex items-center justify-center gap-2">
        <Sparkles className="w-4 h-4 text-blue-400" />
        <span>CareerPath Operational: Predictive Placement Machine Learning &amp; SHAP Feature Attribution Active</span>
      </div>

      {/* Main Header */}
      <header className="border-b border-slate-100 sticky top-0 bg-white/90 backdrop-blur-md z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <Link to="/" className="outline-none focus-visible:ring-2 focus-visible:ring-slate-900 rounded-xl p-1">
            <BrandLogo size="md" showTagline={true} />
          </Link>

          <div className="flex items-center gap-3">
            <Link
              to="/login"
              className="px-4 py-2 text-xs font-semibold text-slate-700 hover:text-slate-900 rounded-xl hover:bg-slate-100/80 transition-all duration-180 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
            >
              Sign In
            </Link>
            <Link
              to="/register"
              className="px-4 py-2 text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 rounded-xl shadow-xs transition-all duration-180 hover:-translate-y-0.5 hover:shadow-md active:translate-y-0 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
            >
              Student Portal
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-16 sm:py-24 px-4 sm:px-6 bg-gradient-to-b from-slate-50/80 via-white to-white border-b border-slate-100">
        <div className="max-w-5xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-blue-50 border border-blue-200 text-blue-800 text-xs font-bold mb-6">
            <Cpu className="w-4 h-4 text-blue-600" />
            <span>AI-Driven Placement Readiness &amp; Institutional Analytics</span>
          </div>

          <h1 className="text-4xl sm:text-5xl font-black text-slate-900 tracking-tight leading-tight sm:leading-tight mb-6">
            Empowering Campus Recruitment with <br className="hidden sm:inline" />
            <span className="text-slate-900 underline decoration-blue-600 decoration-4 underline-offset-6">
              Predictive Machine Learning
            </span>
          </h1>

          <p className="text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed mb-8">
            Assess academic milestones, technical proficiency, and internship experiences.
            Deliver data-backed placement guidance to students while providing Training &amp; Placement
            Officers with calibrated institutional cohort analytics.
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-3.5 max-w-md mx-auto">
            <Link
              to="/login"
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl text-sm font-bold text-white bg-slate-900 hover:bg-slate-800 shadow-xs hover:shadow-md transition-all duration-180 hover:-translate-y-0.5 active:translate-y-0 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none group"
            >
              Access System Portals
              <ArrowRight className="w-4.5 h-4.5 group-hover:translate-x-1 transition-transform duration-180" />
            </Link>
            <Link
              to="/register"
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl text-sm font-bold text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 hover:border-slate-400/80 transition-all duration-180 hover:-translate-y-0.5 active:translate-y-0 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
            >
              Student Registration
            </Link>
          </div>

          <div className="mt-8 text-xs text-slate-500 flex flex-wrap items-center justify-center gap-6">
            <span className="flex items-center gap-1.5 font-medium">
              <ShieldCheck className="w-4.5 h-4.5 text-emerald-600" /> Role-Based Security
            </span>
            <span className="flex items-center gap-1.5 font-medium">
              <Brain className="w-4.5 h-4.5 text-blue-600" /> SHAP Feature Attribution
            </span>
            <span className="flex items-center gap-1.5 font-medium">
              <Database className="w-4.5 h-4.5 text-indigo-600" /> Fast SQLite &amp; SQLAlchemy Core
            </span>
          </div>
        </div>
      </section>

      {/* Module Overview Cards */}
      <section className="py-16 px-4 sm:px-6 max-w-7xl mx-auto w-full">
        <div className="text-center mb-12">
          <h2 className="text-2xl font-bold text-slate-900">System Architecture Modules</h2>
          <p className="text-xs text-slate-500 mt-1 max-w-md mx-auto">
            Explore dedicated workflows engineered for students and placement administrators.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {/* Card 1 */}
          <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs card-lift flex flex-col justify-between">
            <div>
              <div className="w-12 h-12 rounded-xl bg-blue-50 border border-blue-100 flex items-center justify-center text-blue-700 mb-4 transition-transform duration-200 group-hover:scale-105">
                <Brain className="w-6 h-6" strokeWidth={1.85} />
              </div>
              <h3 className="text-base font-bold text-slate-900 mb-2">Student Predictive Simulator</h3>
              <p className="text-xs text-slate-600 leading-relaxed mb-4">
                Comprehensive student profiles capturing CGPA, backlogs, technical skill sets, internships, and aptitude scores.
              </p>
            </div>
            <Link
              to="/student/dashboard"
              className="text-xs font-bold text-blue-600 hover:text-blue-800 inline-flex items-center gap-1 transition-colors group/link"
            >
              Explore Student Workspace
              <ArrowRight className="w-3.5 h-3.5 group-hover/link:translate-x-1 transition-transform duration-180" />
            </Link>
          </div>

          {/* Card 2 */}
          <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs card-lift flex flex-col justify-between">
            <div>
              <div className="w-12 h-12 rounded-xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-700 mb-4 transition-transform duration-200 group-hover:scale-105">
                <BarChart className="w-6 h-6" strokeWidth={1.85} />
              </div>
              <h3 className="text-base font-bold text-slate-900 mb-2">Institutional Analytics</h3>
              <p className="text-xs text-slate-600 leading-relaxed mb-4">
                Cohort-level insights, department-wise placement distributions, batch trends, and segregated actual vs predicted metrics.
              </p>
            </div>
            <Link
              to="/admin/dashboard"
              className="text-xs font-bold text-blue-600 hover:text-blue-800 inline-flex items-center gap-1 transition-colors group/link"
            >
              Explore TPO Dashboard
              <ArrowRight className="w-3.5 h-3.5 group-hover/link:translate-x-1 transition-transform duration-180" />
            </Link>
          </div>

          {/* Card 3 */}
          <div className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs card-lift flex flex-col justify-between">
            <div>
              <div className="w-12 h-12 rounded-xl bg-slate-100 border border-slate-200 flex items-center justify-center text-slate-800 mb-4 transition-transform duration-200 group-hover:scale-105">
                <Cpu className="w-6 h-6" strokeWidth={1.85} />
              </div>
              <h3 className="text-base font-bold text-slate-900 mb-2">Model Performance Engine</h3>
              <p className="text-xs text-slate-600 leading-relaxed mb-4">
                Benchmarking Logistic Regression, Random Forest, SVM, and XGBoost classifiers with planned SHAP explainability.
              </p>
            </div>
            <Link
              to="/admin/model-performance"
              className="text-xs font-bold text-blue-600 hover:text-blue-800 inline-flex items-center gap-1 transition-colors group/link"
            >
              View Model Benchmarks
              <ArrowRight className="w-3.5 h-3.5 group-hover/link:translate-x-1 transition-transform duration-180" />
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="mt-auto border-t border-slate-200 bg-slate-50 py-8 px-4 sm:px-6 text-center text-xs text-slate-500">
        <p className="font-semibold text-slate-800">CareerPath — Student Placement Prediction System</p>
        <p className="mt-1">FastAPI Backend &amp; SQLite Database • Scikit-Learn &amp; SHAP Inference • React &amp; Tailwind CSS</p>
      </footer>
    </div>
  )
}
