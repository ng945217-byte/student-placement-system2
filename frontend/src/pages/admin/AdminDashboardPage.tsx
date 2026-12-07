import { useState, useMemo, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  Users,
  GraduationCap,
  Award,
  TrendingUp,
  Search,
  Eye,
  Database,
  Cpu,
  Brain,
  Loader2,
  Code2,
  FolderGit2,
  Briefcase,
  AlertCircle,
  ExternalLink,
} from 'lucide-react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  AreaChart,
  Area,
} from 'recharts'
import { StatCard } from '../../components/common/StatCard'
import { StatusBadge } from '../../components/common/StatusBadge'
import { Modal } from '../../components/common/Modal'
import {
  adminService,
  MOCK_ADMIN_KPIS,
  MOCK_DEPARTMENT_STATS,
  MOCK_BATCH_STATS,
} from '../../api/adminService'
import type { StudentProfile, StudentDossier, AdminKpis, DepartmentPlacementStat, BatchPlacementStat } from '../../types'

export default function AdminDashboardPage() {
  const navigate = useNavigate()
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedDept, setSelectedDept] = useState('All')
  const [selectedStatus, setSelectedStatus] = useState('All')

  const handleOpenDossier = (student: StudentProfile) => {
    navigate(`/admin/students/${student.id}`)
  }

  const [kpis, setKpis] = useState<AdminKpis>(MOCK_ADMIN_KPIS)
  const [deptStats, setDeptStats] = useState<DepartmentPlacementStat[]>(MOCK_DEPARTMENT_STATS)
  const [batchStats, setBatchStats] = useState<BatchPlacementStat[]>(MOCK_BATCH_STATS)
  const [students, setStudents] = useState<StudentProfile[]>([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    async function loadDashboardData() {
      try {
        const [kpiRes, deptRes, batchRes, studRes] = await Promise.allSettled([
          adminService.getKpis(),
          adminService.getDepartmentStats(),
          adminService.getBatchStats(),
          adminService.getStudents(),
        ])

        if (kpiRes.status === 'fulfilled') setKpis(kpiRes.value)
        if (deptRes.status === 'fulfilled') setDeptStats(deptRes.value)
        if (batchRes.status === 'fulfilled') setBatchStats(batchRes.value)
        if (studRes.status === 'fulfilled') setStudents(studRes.value)
      } catch {
        // Fallback to initial values
      } finally {
        setIsLoading(false)
      }
    }
    loadDashboardData()
  }, [])

  // Filtered student list
  const filteredStudents = useMemo(() => {
    return students.filter((student) => {
      const matchesSearch =
        student.full_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        student.roll_number.toLowerCase().includes(searchQuery.toLowerCase()) ||
        student.email.toLowerCase().includes(searchQuery.toLowerCase())

      const matchesDept =
        selectedDept === 'All' || student.department.includes(selectedDept)

      const matchesStatus =
        selectedStatus === 'All' || student.placement_status === selectedStatus

      return matchesSearch && matchesDept && matchesStatus
    })
  }, [students, searchQuery, selectedDept, selectedStatus])

  return (
    <div className="space-y-6">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
            Campus Placement Analytics & Executive Overview
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Institutional recruitment statistics for Academic Year 2026–2027.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Link
            to="/admin/dataset"
            className="btn-interactive inline-flex items-center gap-2 px-3.5 py-2.5 rounded-xl text-xs font-semibold text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 hover:border-slate-400 transition-all duration-180 ease-out shadow-xs group"
          >
            <Database className="w-4 h-4 text-slate-500 group-hover:text-slate-900 group-hover:scale-110 transition-all duration-180" />
            <span>Dataset Management</span>
          </Link>
          <Link
            to="/admin/model-performance"
            className="btn-interactive inline-flex items-center gap-2 px-3.5 py-2.5 rounded-xl text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-all duration-180 ease-out shadow-md shadow-slate-900/10 group"
          >
            <Cpu className="w-4 h-4 text-blue-300 group-hover:text-white group-hover:scale-110 transition-all duration-180" />
            <span>Model Benchmarks</span>
          </Link>
        </div>
      </div>

      {isLoading ? (
        <div className="bg-white rounded-2xl border border-slate-200/80 p-12 text-center flex flex-col items-center justify-center">
          <Loader2 className="w-6 h-6 animate-spin text-slate-600 mb-2" />
          <span className="text-xs text-slate-500">Loading institutional analytics...</span>
        </div>
      ) : (
        <>
          {/* KPI Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              title="Registered Students"
              value={kpis.total_registered}
              subtitle="Final year eligible cohort"
              icon={Users}
              trend={{ value: '+14% YoY Growth', isPositive: true }}
              badge="Batch 2026"
              color="navy"
            />
            <StatCard
              title="Eligible Candidates"
              value={kpis.eligible_candidates}
              subtitle="Meeting CGPA ≥ 6.5 & backlogs = 0"
              icon={GraduationCap}
              badge="81.9% of Total"
              color="blue"
            />
            <StatCard
              title="Actual Placements"
              value={kpis.actual_placed}
              subtitle="Confirmed offers received"
              icon={Award}
              trend={{ value: '+5.2% vs last year', isPositive: true }}
              badge="Historical Verified"
              color="emerald"
            />
            <StatCard
              title="Overall Placement Rate"
              value={`${kpis.placement_rate}%`}
              subtitle={`Avg CTC: ₹${kpis.average_package_lpa} LPA`}
              icon={TrendingUp}
              trend={{ value: '+3.1% Target Pace', isPositive: true }}
              badge="On Track"
              color="purple"
            />
          </div>

          {/* Actual versus Predicted Outcomes Callout */}
          <div className="bg-slate-900 text-white rounded-2xl p-6 shadow-sm">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-md bg-slate-800 text-slate-300 text-xs font-semibold mb-2">
                  <Brain className="w-3.5 h-3.5 text-blue-400" />
                  <span>Segregated Data Architecture</span>
                </div>
                <h2 className="text-base font-bold text-white">
                  Actual Placement Outcomes vs Predicted Eligibility
                </h2>
                <p className="text-xs text-slate-300 max-w-2xl mt-1 leading-relaxed">
                  Historical actual hires are strictly segregated from ML-predicted probabilities. Production classifier identifies candidates requiring academic or skill remediation prior to recruitment drives.
                </p>
              </div>
              <div className="flex items-center gap-3 shrink-0">
                <div className="text-right border-r border-slate-700 pr-4">
                  <span className="text-[10px] text-slate-400 block uppercase font-bold">Confirmed Placed</span>
                  <span className="text-2xl font-extrabold text-emerald-400">{kpis.actual_placed}</span>
                </div>
                <div className="text-right">
                  <span className="text-[10px] text-slate-400 block uppercase font-bold">Eligible Pipeline</span>
                  <span className="text-2xl font-extrabold text-blue-400">{kpis.eligible_candidates}</span>
                </div>
              </div>
            </div>
          </div>

          {/* Visual Analytics Charts Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 min-w-0">
            {/* Department-wise Chart */}
            <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs min-w-0 overflow-hidden card-lift">
              <div className="flex items-center justify-between pb-4 border-b border-slate-100 mb-4">
                <div>
                  <h2 className="text-sm font-bold text-slate-900">
                    Department-wise Placement Distribution
                  </h2>
                  <p className="text-xs text-slate-500">
                    Total enrolled vs confirmed placed vs predicted eligible
                  </p>
                </div>
                <span className="text-[10px] font-bold uppercase text-slate-400 bg-slate-100 px-2 py-0.5 rounded">
                  Current Cycle
                </span>
              </div>

              <div className="h-64 w-full min-w-0">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={deptStats}
                    margin={{ top: 10, right: 10, left: -20, bottom: 20 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                    <XAxis
                      dataKey="department"
                      tick={{ fontSize: 10, fill: '#64748b' }}
                      angle={-15}
                      textAnchor="end"
                    />
                    <YAxis tick={{ fontSize: 10, fill: '#64748b' }} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#ffffff',
                        borderColor: '#e2e8f0',
                        borderRadius: '0.5rem',
                        fontSize: '12px',
                      }}
                    />
                    <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }} />
                    <Bar dataKey="total" name="Total Students" fill="#94a3b8" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="placed" name="Actual Placed" fill="#0f172a" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="predicted_eligible" name="Predicted Eligible" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Batch-wise Historical Trend */}
            <div className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs min-w-0 overflow-hidden card-lift">
              <div className="flex items-center justify-between pb-4 border-b border-slate-100 mb-4">
                <div>
                  <h2 className="text-sm font-bold text-slate-900">
                    Batch-wise Multi-Year Placement Trend
                  </h2>
                  <p className="text-xs text-slate-500">
                    Placement success rate (%) progression from 2022 to 2026
                  </p>
                </div>
                <span className="text-[10px] font-bold uppercase text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                  +9.0% 5-Yr Growth
                </span>
              </div>

              <div className="h-64 w-full min-w-0">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart
                    data={batchStats}
                    margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
                  >
                    <defs>
                      <linearGradient id="rateGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#0f172a" stopOpacity={0.2} />
                        <stop offset="95%" stopColor="#0f172a" stopOpacity={0.0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                    <XAxis dataKey="year" tick={{ fontSize: 10, fill: '#64748b' }} />
                    <YAxis domain={[50, 100]} tick={{ fontSize: 10, fill: '#64748b' }} />
                    <Tooltip
                      formatter={(value: number) => [`${value}%`, 'Placement Rate']}
                      contentStyle={{
                        backgroundColor: '#ffffff',
                        borderColor: '#e2e8f0',
                        borderRadius: '0.5rem',
                        fontSize: '12px',
                      }}
                    />
                    <Area
                      type="monotone"
                      dataKey="rate"
                      stroke="#0f172a"
                      strokeWidth={2.5}
                      fillOpacity={1}
                      fill="url(#rateGradient)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </>
      )}

      {/* Student Management Table Preview */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs overflow-hidden">
        <div className="p-5 border-b border-slate-100 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h2 className="text-sm font-bold text-slate-900">Student Placement Directory</h2>
            <p className="text-xs text-slate-500">
              Filter by department, recruitment status, or query candidate details.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <div className="relative group">
              <Search className="w-4 h-4 text-slate-400 group-focus-within:text-blue-600 absolute left-3.5 top-2.5 transition-colors" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search name, roll no, email..."
                className="pl-10 pr-3.5 py-2 rounded-xl border border-slate-300 hover:border-slate-400 text-xs text-slate-900 bg-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900 transition-all shadow-2xs"
              />
            </div>

            <select
              value={selectedDept}
              onChange={(e) => setSelectedDept(e.target.value)}
              className="px-2.5 py-1.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
            >
              <option value="All">All Departments</option>
              <option value="Computer Science">Computer Science</option>
              <option value="Information Technology">Information Tech</option>
              <option value="Electronics">Electronics</option>
              <option value="Mechanical">Mechanical</option>
            </select>

            <select
              value={selectedStatus}
              onChange={(e) => setSelectedStatus(e.target.value)}
              className="px-2.5 py-1.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white"
            >
              <option value="All">All Statuses</option>
              <option value="Placed">Placed</option>
              <option value="Eligible">Eligible</option>
              <option value="In Process">In Process</option>
              <option value="Not Placed">Not Placed</option>
            </select>
          </div>
        </div>

        {/* Table Content */}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50/80 text-slate-500 font-semibold border-b border-slate-200 uppercase tracking-wider text-[10px]">
              <tr>
                <th className="px-5 py-3.5">Candidate Name</th>
                <th className="px-5 py-3.5">Roll Number</th>
                <th className="px-5 py-3.5">Department</th>
                <th className="px-5 py-3.5">CGPA</th>
                <th className="px-5 py-3.5">Backlogs</th>
                <th className="px-5 py-3.5">Placement Probability</th>
                <th className="px-5 py-3.5">Placement Status</th>
                <th className="px-5 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {filteredStudents.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-5 py-8 text-center text-slate-400 italic">
                    No matching student records found for the applied filters.
                  </td>
                </tr>
              ) : (
                filteredStudents.map((student) => (
                  <tr key={student.id} className="hover:bg-slate-50/60 transition-colors">
                    <td className="px-5 py-3.5 font-semibold text-slate-900">
                      {student.full_name}
                      <span className="block text-[11px] font-normal text-slate-400">
                        {student.email}
                      </span>
                    </td>
                    <td className="px-5 py-3.5 font-mono text-slate-600">
                      {student.roll_number || (
                        <span className="text-slate-400 italic">Not Provided</span>
                      )}
                    </td>
                    <td className="px-5 py-3.5">{student.department}</td>
                    <td className="px-5 py-3.5 font-semibold text-slate-900">
                      {student.cgpa > 0 ? (
                        student.cgpa.toFixed(2)
                      ) : (
                        <span className="text-slate-400 font-normal">Not Provided</span>
                      )}
                    </td>
                    <td className="px-5 py-3.5">
                      <span
                        className={
                          student.backlogs === 0
                            ? 'text-emerald-600 font-medium'
                            : 'text-rose-600 font-medium'
                        }
                      >
                        {student.backlogs}
                      </span>
                    </td>
                    <td className="px-5 py-3.5">
                      {student.latest_prediction_probability !== null &&
                      student.latest_prediction_probability !== undefined ? (
                        <div className="flex items-center gap-1.5">
                          <span className="font-mono font-bold text-slate-900">
                            {(student.latest_prediction_probability * 100).toFixed(0)}%
                          </span>
                          <span
                            className={`text-[10px] font-bold px-1.5 py-0.5 rounded border ${
                              student.latest_prediction_probability >= 0.6
                                ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                                : 'bg-rose-50 text-rose-700 border-rose-200'
                            }`}
                          >
                            {student.latest_predicted_outcome ||
                              (student.latest_prediction_probability >= 0.6
                                ? 'Placed'
                                : 'Not Placed')}
                          </span>
                        </div>
                      ) : (
                        <span className="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-medium bg-slate-100 text-slate-500 border border-slate-200">
                          Prediction Not Available
                        </span>
                      )}
                    </td>
                    <td className="px-5 py-3.5">
                      <StatusBadge status={student.placement_status} size="sm" />
                    </td>
                    <td className="px-5 py-3.5 text-right">
                      <button
                        type="button"
                        onClick={() => handleOpenDossier(student)}
                        className="btn-interactive inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold text-slate-700 hover:text-slate-900 bg-slate-100/80 hover:bg-slate-200/80 transition-all duration-180 group/btn shadow-2xs"
                      >
                        <Eye className="w-4 h-4 text-slate-500 group-hover/btn:text-slate-900 group-hover/btn:scale-115 transition-all duration-180" />
                        <span>View Dossier</span>
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        <div className="p-4 border-t border-slate-100 bg-slate-50/40 text-xs text-slate-500 flex items-center justify-between">
          <span>
            Showing {filteredStudents.length} of {students.length} student records
          </span>
          <Link
            to="/admin/students"
            className="font-semibold text-slate-900 hover:underline inline-flex items-center gap-1"
          >
            Open Full Student Directory &rarr;
          </Link>
        </div>
      </div>

    </div>
  )
}
