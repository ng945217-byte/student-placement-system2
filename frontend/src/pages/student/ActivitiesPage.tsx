import { useState, useEffect } from 'react'
import {
  Award,
  Plus,
  Briefcase,
  FileCheck,
  Building,
  Trash2,
  Loader2,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react'
import { Modal } from '../../components/common/Modal'
import { studentService } from '../../api/studentService'
import type { ActivityItem } from '../../types'

export default function ActivitiesPage() {
  const [activities, setActivities] = useState<ActivityItem[]>([])
  const [loading, setLoading] = useState(true)
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [feedback, setFeedback] = useState<{ message: string; type: 'success' | 'error' } | null>(null)

  // Modal form state
  const [title, setTitle] = useState('')
  const [type, setType] = useState<ActivityItem['type']>('Internship')
  const [organization, setOrganization] = useState('')
  const [duration, setDuration] = useState('3 Months')
  const [description, setDescription] = useState('')

  const fetchActivities = async () => {
    try {
      const data = await studentService.getActivities()
      setActivities(data)
    } catch {
      setFeedback({ message: 'Failed to load credentials from server.', type: 'error' })
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchActivities()
  }, [])

  const handleAddActivity = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!title.trim() || !organization.trim()) return

    setIsSubmitting(true)
    setFeedback(null)
    try {
      const created = await studentService.createActivity({
        title: title.trim(),
        type,
        organization: organization.trim(),
        duration,
        description: description.trim(),
      })
      setActivities([created, ...activities])
      setIsModalOpen(false)
      setTitle('')
      setOrganization('')
      setDescription('')
      setFeedback({ message: `Credential "${created.title}" successfully added.`, type: 'success' })
      setTimeout(() => setFeedback(null), 3500)
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to save activity credential.')
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleDeleteActivity = async (id: string) => {
    try {
      await studentService.deleteActivity(id)
      setActivities(activities.filter((a) => a.id !== id))
    } catch {
      alert('Failed to remove activity credential.')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
            Internships & Professional Activities
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Work experience, industry certifications, co-curricular positions, and leadership tracks.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setIsModalOpen(true)}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-all duration-180 ease-out shadow-xs hover:shadow-md hover:-translate-y-0.5 active:translate-y-0 active:scale-[0.98] focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none group"
        >
          <Plus className="w-4 h-4 group-hover:scale-110 transition-transform duration-180" />
          Add Credential
        </button>
      </div>

      {feedback && (
        <div
          className={`p-3.5 rounded-lg border text-xs flex items-center gap-2 ${
            feedback.type === 'success'
              ? 'bg-emerald-50 border-emerald-200 text-emerald-800'
              : 'bg-rose-50 border-rose-200 text-rose-800'
          }`}
        >
          {feedback.type === 'success' ? (
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
          ) : (
            <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
          )}
          <span>{feedback.message}</span>
        </div>
      )}

      {loading ? (
        <div className="bg-white rounded-2xl border border-slate-200/80 p-12 text-center flex flex-col items-center justify-center">
          <Loader2 className="w-6 h-6 animate-spin text-slate-600 mb-2" />
          <span className="text-xs text-slate-500">Loading experience credentials...</span>
        </div>
      ) : activities.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200/80 p-12 text-center flex flex-col items-center justify-center">
          <Award className="w-8 h-8 text-slate-400 mb-2" />
          <h4 className="text-sm font-bold text-slate-900">No credentials registered yet</h4>
          <p className="text-xs text-slate-500 mt-1 max-w-sm">
            Internship experience and verified certifications directly improve your placement classification odds.
          </p>
          <button
            onClick={() => setIsModalOpen(true)}
            className="mt-4 px-4 py-2 rounded-lg text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800"
          >
            Add First Internship or Certification
          </button>
        </div>
      ) : (
        /* Activities Grid */
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {activities.map((item) => {
            const isInternship = item.type === 'Internship'
            return (
              <div
                key={item.id}
                className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-xs flex flex-col justify-between card-lift"
              >
                <div>
                  <div className="flex items-start justify-between gap-3 mb-2">
                    <div className="flex items-center gap-2">
                      <div className="w-8 h-8 rounded-lg bg-slate-100 flex items-center justify-center text-slate-700">
                        {isInternship ? <Briefcase className="w-4 h-4" /> : <FileCheck className="w-4 h-4" />}
                      </div>
                      <div>
                        <span className="text-[10px] uppercase font-bold text-blue-700 bg-blue-50 border border-blue-200 px-2 py-0.5 rounded">
                          {item.type}
                        </span>
                        <h3 className="text-sm font-bold text-slate-900 mt-1">{item.title}</h3>
                      </div>
                    </div>
                    <button
                      onClick={() => handleDeleteActivity(item.id)}
                      className="text-slate-400 hover:text-rose-600 p-1 rounded"
                      title="Delete credential"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>

                  <p className="text-xs text-slate-600 leading-relaxed mt-2 mb-4">
                    {item.description}
                  </p>
                </div>

                <div className="pt-4 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
                  <span className="flex items-center gap-1.5 font-medium text-slate-700">
                    <Building className="w-3.5 h-3.5 text-slate-400" />
                    {item.organization}
                  </span>
                  <span className="text-[11px] font-mono text-slate-400">
                    {item.duration}
                  </span>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {/* Add Activity Modal */}
      <Modal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title="Add Experience or Credential"
      >
        <form onSubmit={handleAddActivity} className="space-y-4 text-xs">
          <div>
            <label className="block font-semibold text-slate-700 mb-1">Title / Designation</label>
            <input
              type="text"
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. Software Engineering Intern"
              className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs focus:ring-1 focus:ring-slate-900"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block font-semibold text-slate-700 mb-1">Category Type</label>
              <select
                value={type}
                onChange={(e) => setType(e.target.value as ActivityItem['type'])}
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs"
              >
                <option value="Internship">Internship</option>
                <option value="Certification">Industry Certification</option>
                <option value="Extracurricular">Co-Curricular / Competition</option>
                <option value="Leadership">Student Leadership</option>
              </select>
            </div>

            <div>
              <label className="block font-semibold text-slate-700 mb-1">Duration / Tenure</label>
              <input
                type="text"
                value={duration}
                onChange={(e) => setDuration(e.target.value)}
                placeholder="e.g. 3 Months, Summer 2026"
                className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs"
              />
            </div>
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">
              Organization / Issuing Body
            </label>
            <input
              type="text"
              required
              value={organization}
              onChange={(e) => setOrganization(e.target.value)}
              placeholder="e.g. AWS, Microsoft, Razorpay"
              className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs"
            />
          </div>

          <div>
            <label className="block font-semibold text-slate-700 mb-1">Description & Key Contributions</label>
            <textarea
              rows={3}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Describe tasks performed, technologies used, or certifications earned..."
              className="w-full px-3 py-2 rounded-lg border border-slate-300 text-xs"
            />
          </div>

          <div className="pt-4 flex justify-end gap-2 border-t border-slate-100">
            <button
              type="button"
              onClick={() => setIsModalOpen(false)}
              className="px-4 py-2 rounded-lg text-xs font-semibold text-slate-600 hover:bg-slate-100"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting}
              className="px-4 py-2 rounded-lg text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 disabled:opacity-50"
            >
              {isSubmitting ? 'Saving...' : 'Save Credential'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
