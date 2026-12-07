import apiClient from './client'
import type {
  AdminKpis,
  StudentProfile,
  StudentDossier,
  DepartmentPlacementStat,
  BatchPlacementStat,
  ModelMetricComparison
} from '../types'

export const MOCK_ADMIN_KPIS: AdminKpis = {
  total_registered: 0,
  eligible_candidates: 0,
  actual_placed: 0,
  placement_rate: 0,
  average_package_lpa: 0,
  companies_visited: 0,
}

export const MOCK_DEPARTMENT_STATS: DepartmentPlacementStat[] = []
export const MOCK_BATCH_STATS: BatchPlacementStat[] = []
export const MOCK_MODEL_METRICS: ModelMetricComparison[] = []
export const MOCK_STUDENTS_LIST: StudentProfile[] = []

export const adminService = {
  async getKpis(): Promise<AdminKpis> {
    const response = await apiClient.get<any>('/admin/analytics')
    const d = response.data
    return {
      total_registered: d.total_registered ?? d.total_students ?? 0,
      eligible_candidates: d.eligible_candidates ?? 0,
      actual_placed: d.actual_placed ?? d.placed_count ?? 0,
      placement_rate: d.placement_rate ?? d.placement_rate_percent ?? 0,
      average_package_lpa: d.average_package_lpa ?? 6.8,
      companies_visited: d.companies_visited ?? 0,
    }
  },

  async getDepartmentStats(): Promise<DepartmentPlacementStat[]> {
    const response = await apiClient.get<any>('/admin/analytics')
    const list = response.data.department_stats || []
    return list.map((item: any) => ({
      department: item.department,
      total: item.total,
      placed: item.placed,
      predicted_eligible: item.predicted_eligible,
    }))
  },

  async getBatchStats(): Promise<BatchPlacementStat[]> {
    const response = await apiClient.get<any>('/admin/analytics')
    const list = response.data.batch_stats || []
    return list.map((item: any) => ({
      year: item.year,
      placed: item.placed,
      total: item.total,
      rate: item.rate,
    }))
  },

  async getStudents(params?: {
    search?: string
    department?: string
    batch?: string
    placement_status?: string
  }): Promise<StudentProfile[]> {
    const response = await apiClient.get<any>('/admin/students', { params })
    const items = Array.isArray(response.data) ? response.data : (response.data.items || [])
    return items.map((s: any) => ({
      id: s.id,
      user_id: s.user_id,
      full_name: s.full_name,
      email: s.email,
      roll_number: s.roll_number || '',
      gender: s.gender || 'Not Specified',
      department: s.department || 'General',
      batch: s.batch || '2023 - 2027',
      phone: s.phone || '',
      address: s.address || '',
      created_at: s.created_at,
      profile_completion_status: s.profile_completion_status || 'In Progress',
      latest_prediction_probability: s.latest_prediction_probability ?? null,
      latest_predicted_outcome: s.latest_predicted_outcome ?? null,
      latest_prediction_date: s.latest_prediction_date ?? null,
      model_version: s.model_version ?? null,
      ssc_percentage: s.ssc_percentage || 0,
      hsc_percentage: s.hsc_percentage || 0,
      degree_percentage: s.degree_percentage || 0,
      degree_type: s.degree_type || 'B.Tech',
      cgpa: s.cgpa || 0,
      backlogs: s.backlogs || 0,
      work_experience: !!s.work_experience,
      internships_count: s.internships_count || 0,
      etest_percentage: s.etest_percentage || 0,
      communication_score: s.communication_score || 0,
      placement_status: s.placement_status || 'Eligible',
      company: s.company,
      package_lpa: s.package_lpa,
    }))
  },

  async getStudentDetail(id: number): Promise<StudentDossier> {
    const response = await apiClient.get<any>(`/admin/students/${id}`)
    const data = response.data

    // Normalize projects tech_stack to ensure it is always an array of strings
    const projects = Array.isArray(data.projects)
      ? data.projects.map((p: any) => ({
          ...p,
          id: String(p.id),
          tech_stack: Array.isArray(p.tech_stack)
            ? p.tech_stack
            : typeof p.tech_stack === 'string'
            ? p.tech_stack.split(',').map((s: string) => s.trim()).filter(Boolean)
            : [],
        }))
      : []

    // Normalize skills
    const skills = Array.isArray(data.skills)
      ? data.skills.map((s: any) => ({
          ...s,
          name: s.name || s.skill_name || 'Skill',
          category: s.category || 'General',
          proficiency: s.proficiency || 'Intermediate',
        }))
      : []

    return {
      ...data,
      projects,
      skills,
      internships: Array.isArray(data.internships) ? data.internships : [],
      predictions: Array.isArray(data.predictions) ? data.predictions : [],
      activities: Array.isArray(data.activities) ? data.activities : [],
    }
  },

  async recordPlacement(studentId: number, payload: {
    company: string
    package_lpa: number
    role_title?: string
    offer_date?: string
    status?: string
  }): Promise<any> {
    const response = await apiClient.post<any>(`/admin/students/${studentId}/placement`, payload)
    return response.data
  },

  async getModelMetrics(): Promise<ModelMetricComparison[]> {
    const response = await apiClient.get<any[]>('/admin/model-metrics')
    return response.data.map((m: any) => ({
      name: `${m.algorithm} (${m.model_name})`,
      accuracy: Math.round(m.accuracy * 1000) / 10,
      precision: Math.round(m.precision * 1000) / 10,
      recall: Math.round(m.recall * 1000) / 10,
      f1_score: Math.round(m.f1_score * 1000) / 10,
      roc_auc: Math.round(m.roc_auc * 100) / 100,
      is_active: m.is_active,
      type: m.algorithm,
    }))
  },
}
