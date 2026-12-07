import { useState, useMemo, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Search,
  Eye,
  Download,
  Loader2,
  CheckCircle2,
} from 'lucide-react'
import { StatusBadge } from '../../components/common/StatusBadge'
import { adminService } from '../../api/adminService'
import type { StudentProfile } from '../../types'

export default function StudentManagementPage() {
  const navigate = useNavigate()
  const [students, setStudents] = useState<StudentProfile[]>([])
  const [loading, setLoading] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedDept, setSelectedDept] = useState('All')
  const [selectedStatus, setSelectedStatus] = useState('All')
  const [minCgpa, setMinCgpa] = useState('0')
  const [toastMessage, setToastMessage] = useState<string | null>(null)

  const loadStudents = async () => {
    setLoading(true)
    try {
      const data = await adminService.getStudents()
      setStudents(data)
    } catch {
      // Fallback
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadStudents()
  }, [])

  const handleInspectStudent = (student: StudentProfile) => {
    navigate(`/admin/students/${student.id}`)
  }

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

      const matchesCgpa = (student.cgpa || 0) >= parseFloat(minCgpa)

      return matchesSearch && matchesDept && matchesStatus && matchesCgpa
    })
  }, [students, searchQuery, selectedDept, selectedStatus, minCgpa])

  const handleExportCsv = () => {
    if (filteredStudents.length === 0) return
    const headers = [
      'Full Name',
      'Roll Number',
      'Email',
      'Department',
      'Batch',
      'Registered Date',
      'Profile Status',
      'CGPA',
      'Latest Placement Probability',
      'Placement Status',
    ]
    const rows = filteredStudents.map((s) => [
      `"${s.full_name}"`,
      `"${s.roll_number || 'Not Provided'}"`,
      `"${s.email}"`,
      `"${s.department}"`,
      `"${s.batch}"`,
      s.created_at ? `"${new Date(s.created_at).toLocaleDateString()}"` : '"N/A"',
      `"${s.profile_completion_status || 'In Progress'}"`,
      s.cgpa || 0,
      s.latest_prediction_probability != null
        ? `"${(s.latest_prediction_probability * 100).toFixed(1)}%"`
        : '"Prediction Not Available"',
      `"${s.placement_status}"`,
    ])
    const csvContent = [headers.join(','), ...rows.map((r) => r.join(','))].join('\n')
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `student_placement_records_${Date.now()}.csv`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    setToastMessage(`Exported ${filteredStudents.length} student records to CSV.`)
    setTimeout(() => setToastMessage(null), 3500)
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
            Comprehensive Student Directory
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Audit academic metrics, placement readiness, and company offers across departments.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleExportCsv}
            disabled={filteredStudents.length === 0}
            className="btn-interactive inline-flex items-center gap-2 px-3.5 py-2.5 rounded-xl text-xs font-semibold text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 hover:border-slate-400 transition-all duration-180 ease-out shadow-xs disabled:opacity-50 disabled:pointer-events-none group cursor-pointer"
          >
            <Download className="w-4 h-4 text-slate-500 group-hover:text-slate-900 group-hover:scale-110 transition-all duration-180" />
            <span>Export CSV</span>
          </button>
        </div>
      </div>

      {toastMessage && (
        <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Filter Toolbar */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-4 shadow-xs">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="relative group">
            <Search className="w-4 h-4 text-slate-400 group-focus-within:text-blue-600 absolute left-3.5 top-3 transition-colors" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search by name, roll, email..."
              className="w-full pl-9 pr-3.5 py-2 rounded-xl border border-slate-200 bg-slate-50/50 text-xs focus:bg-white focus:outline-none focus:ring-2 focus:ring-slate-900/10 focus:border-slate-400 transition-all"
            />
          </div>

          <div>
            <select
              value={selectedDept}
              onChange={(e) => setSelectedDept(e.target.value)}
              className="w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-slate-50/50 text-xs focus:bg-white focus:outline-none focus:ring-2 focus:ring-slate-900/10 focus:border-slate-400 transition-all"
            >
              <option value="All">All Departments</option>
              <option value="Computer Science">Computer Science & Engineering</option>
              <option value="Information Technology">Information Technology</option>
              <option value="Electronics">Electronics & Telecommunication</option>
              <option value="Mechanical">Mechanical Engineering</option>
            </select>
          </div>

          <div>
            <select
              value={selectedStatus}
              onChange={(e) => setSelectedStatus(e.target.value)}
              className="w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-slate-50/50 text-xs focus:bg-white focus:outline-none focus:ring-2 focus:ring-slate-900/10 focus:border-slate-400 transition-all"
            >
              <option value="All">All Statuses</option>
              <option value="Eligible">Eligible</option>
              <option value="Placed">Placed</option>
              <option value="In Process">In Process</option>
              <option value="Not Placed">Not Placed</option>
            </select>
          </div>

          <div>
            <select
              value={minCgpa}
              onChange={(e) => setMinCgpa(e.target.value)}
              className="w-full px-3.5 py-2 rounded-xl border border-slate-200 bg-slate-50/50 text-xs focus:bg-white focus:outline-none focus:ring-2 focus:ring-slate-900/10 focus:border-slate-400 transition-all"
            >
              <option value="0">All CGPA Ranges</option>
              <option value="7.0">CGPA ≥ 7.0</option>
              <option value="7.5">CGPA ≥ 7.5</option>
              <option value="8.0">CGPA ≥ 8.0</option>
              <option value="8.5">CGPA ≥ 8.5</option>
              <option value="9.0">CGPA ≥ 9.0</option>
            </select>
          </div>
        </div>
      </div>

      {/* Students Data Table */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50/80 text-slate-500 font-semibold border-b border-slate-200 uppercase tracking-wider text-[10px]">
              <tr>
                <th className="px-5 py-3.5">Candidate Name</th>
                <th className="px-5 py-3.5">Roll / PRN</th>
                <th className="px-5 py-3.5">Department & Batch</th>
                <th className="px-5 py-3.5">Registered</th>
                <th className="px-5 py-3.5">Profile Status</th>
                <th className="px-5 py-3.5">CGPA</th>
                <th className="px-5 py-3.5">Placement Probability</th>
                <th className="px-5 py-3.5">Recruitment Status</th>
                <th className="px-5 py-3.5 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {loading ? (
                <tr>
                  <td colSpan={9} className="px-5 py-8 text-center text-slate-400">
                    <Loader2 className="w-5 h-5 animate-spin mx-auto mb-2 text-slate-500" />
                    Loading student directory...
                  </td>
                </tr>
              ) : filteredStudents.length === 0 ? (
                <tr>
                  <td colSpan={9} className="px-5 py-10 text-center text-slate-400 italic">
                    No candidates found matching the active search & filter conditions.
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
                    <td className="px-5 py-3.5">
                      <span className="font-medium text-slate-800">{student.department}</span>
                      <span className="block text-[11px] text-slate-400">{student.batch}</span>
                    </td>
                    <td className="px-5 py-3.5 text-slate-600 font-mono text-[11px]">
                      {student.created_at
                        ? new Date(student.created_at).toLocaleDateString()
                        : 'N/A'}
                    </td>
                    <td className="px-5 py-3.5">
                      <span
                        className={`inline-flex items-center px-2 py-0.5 rounded text-[10px] font-bold border ${
                          student.profile_completion_status === 'Complete'
                            ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                            : student.profile_completion_status === 'In Progress'
                            ? 'bg-blue-50 text-blue-700 border-blue-200'
                            : 'bg-slate-100 text-slate-600 border-slate-200'
                        }`}
                      >
                        {student.profile_completion_status || 'In Progress'}
                      </span>
                    </td>
                    <td className="px-5 py-3.5 font-semibold text-slate-900">
                      {student.cgpa > 0 ? (
                        student.cgpa.toFixed(2)
                      ) : (
                        <span className="text-slate-400 font-normal">Not Provided</span>
                      )}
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
                        onClick={() => handleInspectStudent(student)}
                        className="btn-interactive inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold text-slate-700 hover:text-slate-900 bg-slate-100/80 hover:bg-slate-200/80 group/btn shadow-2xs cursor-pointer"
                      >
                        <Eye className="w-4 h-4 text-slate-500 group-hover/btn:text-slate-900 group-hover/btn:scale-115 transition-all duration-180" />
                        <span>Inspect</span>
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        <div className="p-4 border-t border-slate-100 bg-slate-50/40 text-xs text-slate-500 flex items-center justify-between">
          <span>Displaying {filteredStudents.length} candidate profiles matching criteria</span>
          <span className="text-slate-400">Live Database Records</span>
        </div>
      </div>
    </div>
  )
}
