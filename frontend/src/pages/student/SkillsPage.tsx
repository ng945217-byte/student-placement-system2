import { useState, useEffect } from 'react'
import {
  Code2,
  Plus,
  Trash2,
  Layers,
  Loader2,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react'
import { studentService } from '../../api/studentService'
import type { SkillItem } from '../../types'

export default function SkillsPage() {
  const [skills, setSkills] = useState<SkillItem[]>([])
  const [loading, setLoading] = useState(true)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [newSkillName, setNewSkillName] = useState('')
  const [newSkillCategory, setNewSkillCategory] = useState<SkillItem['category']>('Programming')
  const [newSkillProficiency, setNewSkillProficiency] = useState<SkillItem['proficiency']>('Intermediate')
  const [feedback, setFeedback] = useState<{ message: string; type: 'success' | 'error' } | null>(null)

  useEffect(() => {
    async function loadSkills() {
      try {
        const data = await studentService.getSkills()
        setSkills(data)
      } catch {
        setFeedback({ message: 'Failed to load skills from server.', type: 'error' })
      } finally {
        setLoading(false)
      }
    }
    loadSkills()
  }, [])

  const handleAddSkill = async (e: React.FormEvent) => {
    e.preventDefault()
    const trimmed = newSkillName.trim()
    if (!trimmed) {
      setFeedback({ message: 'Please enter a valid skill name.', type: 'error' })
      return
    }

    setIsSubmitting(true)
    setFeedback(null)
    try {
      const created = await studentService.addSkill(
        trimmed,
        newSkillCategory,
        newSkillProficiency
      )
      const freshSkills = await studentService.getSkills()
      setSkills(freshSkills)
      setNewSkillName('')
      setFeedback({ message: `Skill "${created.name}" saved successfully.`, type: 'success' })
      setTimeout(() => setFeedback(null), 3500)
    } catch (err: any) {
      const detail = err.response?.data?.detail
      let message = 'Failed to add skill.'
      if (typeof detail === 'string') {
        message = detail
      } else if (Array.isArray(detail) && detail[0]?.msg) {
        message = detail[0].msg
      } else if (err.message) {
        message = err.message
      }
      setFeedback({
        message,
        type: 'error',
      })
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleRemoveSkill = async (id: string, skillName?: string) => {
    try {
      await studentService.deleteSkill(id)
      setSkills((prev) => prev.filter((s) => s.id !== id))
      setFeedback({
        message: `Skill ${skillName ? `"${skillName}" ` : ''}removed successfully.`,
        type: 'success',
      })
      setTimeout(() => setFeedback(null), 3000)
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Failed to remove skill.'
      setFeedback({ message: errorMsg, type: 'error' })
    }
  }

  const categories: SkillItem['category'][] = [
    'Programming',
    'Web',
    'Database',
    'Cloud & Tools',
    'Core CS',
  ]

  const getProficiencyBadge = (level: SkillItem['proficiency']) => {
    switch (level) {
      case 'Advanced':
        return 'bg-emerald-50 text-emerald-700 border-emerald-200'
      case 'Intermediate':
        return 'bg-blue-50 text-blue-700 border-blue-200'
      default:
        return 'bg-slate-100 text-slate-700 border-slate-200'
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight">
            Technical Skills & Competencies
          </h1>
          <p className="text-xs sm:text-sm text-slate-500">
            Catalog your verified programming languages, frameworks, systems, and developer tools.
          </p>
        </div>
        <span className="text-xs font-semibold px-3 py-1.5 rounded-full bg-slate-100 text-slate-700 border border-slate-200">
          Total Skills: {skills.length}
        </span>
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

      {/* Add New Skill Card */}
      <div className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs">
        <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3 flex items-center gap-1.5">
          <Plus className="w-4 h-4 text-slate-700" />
          Add Verified Competency
        </h3>
        <form onSubmit={handleAddSkill} className="grid grid-cols-1 sm:grid-cols-4 gap-3">
          <div className="sm:col-span-2">
            <input
              type="text"
              value={newSkillName}
              onChange={(e) => setNewSkillName(e.target.value)}
              placeholder="e.g. Python, Docker, FastApi, PostgreSQL"
              className="w-full px-3.5 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900"
            />
          </div>

          <div>
            <select
              value={newSkillCategory}
              onChange={(e) => setNewSkillCategory(e.target.value as SkillItem['category'])}
              className="w-full px-3 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white focus:outline-none focus:ring-2 focus:ring-slate-900"
            >
              <option value="Programming">Programming</option>
              <option value="Web">Web Development</option>
              <option value="Database">Database & SQL</option>
              <option value="Cloud & Tools">Cloud & DevOps</option>
              <option value="Core CS">Core CS & Algorithms</option>
            </select>
          </div>

          <div className="flex gap-2">
            <select
              value={newSkillProficiency}
              onChange={(e) => setNewSkillProficiency(e.target.value as SkillItem['proficiency'])}
              className="w-full px-3 py-2.5 rounded-lg border border-slate-300 text-xs text-slate-900 bg-white focus:outline-none focus:ring-2 focus:ring-slate-900"
            >
              <option value="Beginner">Beginner</option>
              <option value="Intermediate">Intermediate</option>
              <option value="Advanced">Advanced</option>
            </select>

            <button
              type="submit"
              disabled={isSubmitting || !newSkillName.trim()}
              className="px-4 py-2.5 rounded-xl text-xs font-semibold text-white bg-slate-900 hover:bg-slate-800 transition-all duration-180 ease-out shadow-xs hover:shadow-sm hover:-translate-y-0.5 active:translate-y-0 active:scale-[0.98] disabled:opacity-50 disabled:pointer-events-none focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none shrink-0"
            >
              {isSubmitting ? <Loader2 className="w-4 h-4 animate-spin" /> : 'Add'}
            </button>
          </div>
        </form>
      </div>

      {loading ? (
        <div className="bg-white rounded-2xl border border-slate-200/80 p-12 text-center flex flex-col items-center justify-center">
          <Loader2 className="w-6 h-6 animate-spin text-slate-600 mb-2" />
          <span className="text-xs text-slate-500">Loading verified competencies...</span>
        </div>
      ) : skills.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200/80 p-12 text-center flex flex-col items-center justify-center">
          <Code2 className="w-8 h-8 text-slate-400 mb-2" />
          <h4 className="text-sm font-bold text-slate-900">No skills added yet</h4>
          <p className="text-xs text-slate-500 mt-1 max-w-sm">
            Add programming languages, frameworks, or cloud tools above to build your technical profile.
          </p>
        </div>
      ) : (
        /* Categorized Skills Grid */
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {categories.map((category) => {
            const categorySkills = skills.filter((s) => s.category === category)
            return (
              <div
                key={category}
                className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-xs flex flex-col justify-between card-lift"
              >
                <div>
                  <div className="flex items-center justify-between pb-3 border-b border-slate-100 mb-3">
                    <div className="flex items-center gap-2">
                      <Layers className="w-4 h-4 text-slate-700" />
                      <h3 className="text-xs font-bold text-slate-900">{category}</h3>
                    </div>
                    <span className="text-[11px] text-slate-400 font-mono">
                      {categorySkills.length} Verified
                    </span>
                  </div>

                  {categorySkills.length === 0 ? (
                    <p className="text-xs text-slate-400 italic py-2">No skills registered in this category.</p>
                  ) : (
                    <div className="flex flex-wrap gap-2 pt-1">
                      {categorySkills.map((skill) => (
                        <div
                          key={skill.id}
                          className="group inline-flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50/70 hover:bg-white hover:border-slate-300 hover:shadow-2xs transition-all duration-180 text-xs"
                        >
                          <span className="font-semibold text-slate-800">{skill.name}</span>
                          <span
                            className={`text-[10px] font-bold px-1.5 py-0.5 rounded border transition-colors ${getProficiencyBadge(
                              skill.proficiency
                            )}`}
                          >
                            {skill.proficiency}
                          </span>
                          <button
                            type="button"
                            onClick={() => handleRemoveSkill(skill.id, skill.name)}
                            className="text-slate-400 hover:text-rose-600 transition-colors ml-1 p-0.5 rounded focus-visible:ring-1 focus-visible:ring-rose-500 focus-visible:outline-none"
                            title="Remove skill"
                          >
                            <Trash2 className="w-3.5 h-3.5 group-hover:scale-110 transition-transform duration-150" />
                          </button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
