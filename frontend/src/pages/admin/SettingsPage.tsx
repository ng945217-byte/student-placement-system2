import { useState } from 'react'
import {
  ShieldCheck,
  Save,
  CheckCircle2,
  Sliders,
} from 'lucide-react'

export default function AdminSettingsPage() {
  const [academicYear, setAcademicYear] = useState('2026 - 2027')
  const [minCgpaThreshold, setMinCgpaThreshold] = useState('6.5')
  const [maxAllowedBacklogs, setMaxAllowedBacklogs] = useState('0')
  const [saveSuccess, setSaveSuccess] = useState(false)

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault()
    setSaveSuccess(true)
    setTimeout(() => setSaveSuccess(false), 3500)
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
            Placement Cycle & System Configuration
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Define eligibility thresholds, academic cutoff rules, and notification dispatchers.
          </p>
        </div>
      </div>

      {saveSuccess && (
        <div className="p-3.5 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
          <span>Institutional recruitment thresholds and cycle criteria successfully updated.</span>
        </div>
      )}

      <form onSubmit={handleSave} className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Placement Cycle Rules Card */}
        <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2 pb-4 border-b border-slate-100 mb-5">
              <Sliders className="w-5 h-5 text-slate-700" />
              <h2 className="text-sm font-bold text-slate-900">
                Institutional Eligibility Criteria
              </h2>
            </div>

            <div className="space-y-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  Active Academic Recruitment Cycle
                </label>
                <input
                  type="text"
                  value={academicYear}
                  onChange={(e) => setAcademicYear(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  Default Minimum CGPA Eligibility Cutoff
                </label>
                <input
                  type="number"
                  step="0.1"
                  value={minCgpaThreshold}
                  onChange={(e) => setMinCgpaThreshold(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                />
                <span className="text-[11px] text-slate-400 mt-1 block">
                  Students below this threshold are marked 'Needs Remediation'.
                </span>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  Maximum Permitted Active Standing Backlogs
                </label>
                <select
                  value={maxAllowedBacklogs}
                  onChange={(e) => setMaxAllowedBacklogs(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
                >
                  <option value="0">0 Backlogs (Strict Zero-Deficit Policy)</option>
                  <option value="1">1 Permitted Active Backlog</option>
                  <option value="2">2 Permitted Active Backlogs</option>
                </select>
              </div>
            </div>
          </div>

          <div className="pt-4 border-t border-slate-100 mt-4 flex justify-end">
            <button
              type="submit"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-all duration-180 ease-out shadow-xs hover:shadow-md hover:-translate-y-0.5 active:translate-y-0 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none group"
            >
              <Save className="w-4 h-4 text-slate-300 group-hover:scale-110 transition-transform duration-180" />
              Save Criteria Rules
            </button>
          </div>
        </div>

        {/* Administration & Provisioning Notice Card */}
        <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2 pb-4 border-b border-slate-100 mb-5">
              <ShieldCheck className="w-5 h-5 text-slate-700" />
              <h2 className="text-sm font-bold text-slate-900">
                Administrative Security & Roles
              </h2>
            </div>

            <div className="space-y-4 text-xs text-slate-600">
              <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200">
                <span className="font-bold text-slate-900 block mb-1">Admin Provisioning Model</span>
                <p className="leading-relaxed">
                  To prevent unauthorized privilege escalation, TPO administrator accounts cannot be registered publicly. They are provisioned via the backend seed CLI script in Phase 2.
                </p>
              </div>

              <div className="p-3.5 rounded-xl bg-blue-50/60 border border-blue-200 text-blue-900">
                <span className="font-bold block mb-1">SQLite & Alembic Integration (Phase 2)</span>
                <p className="leading-relaxed">
                  Database schema migrations and encrypted password hashing with <code>passlib[bcrypt]</code> will be enforced across all institutional staff records.
                </p>
              </div>
            </div>
          </div>

          <div className="pt-4 border-t border-slate-100 mt-4 flex items-center justify-between text-xs text-slate-500">
            <span>Security Protocol: <strong>RBAC + OAuth2 (Staged)</strong></span>
            <span>Version: <strong>Phase 1</strong></span>
          </div>
        </div>
      </form>
    </div>
  )
}
