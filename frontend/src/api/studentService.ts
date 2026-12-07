import apiClient from './client'
import type {
  StudentProfile,
  AcademicRecord,
  SkillItem,
  ProjectItem,
  ActivityItem,
  PredictionHistoryItem
} from '../types'

export const INITIAL_STUDENT_PROFILE: StudentProfile = {
  id: 0,
  user_id: 0,
  full_name: '',
  email: '',
  roll_number: '',
  gender: '',
  department: '',
  batch: '',
  ssc_percentage: 0,
  hsc_percentage: 0,
  degree_percentage: 0,
  degree_type: '',
  cgpa: 0,
  backlogs: 0,
  work_experience: false,
  internships_count: 0,
  etest_percentage: 0,
  communication_score: 0,
  placement_status: 'Eligible',
}

export const INITIAL_ACADEMIC_RECORD: AcademicRecord = {
  ssc_percentage: 0,
  ssc_board: '',
  hsc_percentage: 0,
  hsc_board: '',
  hsc_stream: '',
  degree_percentage: 0,
  degree_type: '',
  current_cgpa: 0,
  active_backlogs: 0,
  history_backlogs: 0,
  aptitude_score: 0,
  communication_rating: 0,
}

export const INITIAL_SKILLS: SkillItem[] = []
export const INITIAL_PROJECTS: ProjectItem[] = []
export const INITIAL_ACTIVITIES: ActivityItem[] = []
export const INITIAL_PREDICTION_HISTORY: PredictionHistoryItem[] = []

export const studentService = {
  async getProfile(): Promise<StudentProfile> {
    const response = await apiClient.get<any>('/students/me')
    const raw = response.data
    const profile = raw.profile || raw
    return {
      id: profile.id || raw.id || 0,
      user_id: profile.user_id || raw.id || 0,
      full_name: profile.full_name || raw.full_name || '',
      email: profile.email || raw.email || '',
      roll_number: profile.roll_number || '',
      gender: profile.gender || '',
      department: profile.department || '',
      batch: profile.batch || '',
      phone: profile.phone || '',
      address: profile.address || '',
      created_at: profile.created_at,
      ssc_percentage: profile.ssc_percentage || 0,
      hsc_percentage: profile.hsc_percentage || 0,
      degree_percentage: profile.degree_percentage || 0,
      degree_type: profile.degree_type || '',
      cgpa: profile.cgpa || 0,
      backlogs: profile.backlogs || 0,
      work_experience: !!profile.work_experience,
      internships_count: profile.internships_count || 0,
      etest_percentage: profile.etest_percentage || 0,
      communication_score: profile.communication_score || 0,
      placement_status: profile.placement_status || 'Eligible',
    }
  },

  async updateProfile(profile: Partial<StudentProfile>): Promise<StudentProfile> {
    const response = await apiClient.patch<any>('/students/me', profile)
    const raw = response.data
    return {
      id: raw.id,
      user_id: raw.user_id,
      full_name: raw.full_name,
      email: raw.email,
      roll_number: raw.roll_number || '',
      gender: raw.gender || '',
      department: raw.department || '',
      batch: raw.batch || '',
      phone: raw.phone || '',
      address: raw.address || '',
      created_at: raw.created_at,
      ssc_percentage: raw.ssc_percentage || 0,
      hsc_percentage: raw.hsc_percentage || 0,
      degree_percentage: raw.degree_percentage || 0,
      degree_type: raw.degree_type || '',
      cgpa: raw.cgpa || 0,
      backlogs: raw.backlogs || 0,
      work_experience: !!raw.work_experience,
      internships_count: raw.internships_count || 0,
      etest_percentage: raw.etest_percentage || 0,
      communication_score: raw.communication_score || 0,
      placement_status: raw.placement_status || 'Eligible',
    }
  },

  async getAcademics(): Promise<AcademicRecord> {
    const response = await apiClient.get<any>('/students/me/academics')
    const raw = response.data
    return {
      ssc_percentage: raw.ssc_percentage || 0,
      ssc_board: raw.ssc_board || '',
      hsc_percentage: raw.hsc_percentage || 0,
      hsc_board: raw.hsc_board || '',
      hsc_stream: raw.hsc_stream || '',
      degree_percentage: raw.degree_percentage || 0,
      degree_type: raw.degree_type || '',
      current_cgpa: raw.current_cgpa || 0,
      active_backlogs: raw.active_backlogs || 0,
      history_backlogs: raw.history_backlogs || 0,
      aptitude_score: raw.aptitude_score || 0,
      communication_rating: raw.communication_rating || 0,
    }
  },

  async updateAcademics(academics: Partial<AcademicRecord>): Promise<AcademicRecord> {
    const response = await apiClient.put<any>('/students/me/academics', academics)
    const raw = response.data
    return {
      ssc_percentage: raw.ssc_percentage || 0,
      ssc_board: raw.ssc_board || '',
      hsc_percentage: raw.hsc_percentage || 0,
      hsc_board: raw.hsc_board || '',
      hsc_stream: raw.hsc_stream || '',
      degree_percentage: raw.degree_percentage || 0,
      degree_type: raw.degree_type || '',
      current_cgpa: raw.current_cgpa || 0,
      active_backlogs: raw.active_backlogs || 0,
      history_backlogs: raw.history_backlogs || 0,
      aptitude_score: raw.aptitude_score || 0,
      communication_rating: raw.communication_rating || 0,
    }
  },

  async getSkills(): Promise<SkillItem[]> {
    const response = await apiClient.get<any[]>('/students/me/skills')
    return response.data.map((s) => ({
      id: String(s.id),
      name: s.name || s.skill_name || '',
      category: (s.category as any) || 'Core CS',
      proficiency: (typeof s.proficiency === 'string' && s.proficiency)
        ? (s.proficiency as any)
        : (s.proficiency_level >= 4 ? 'Advanced' : s.proficiency_level >= 3 ? 'Intermediate' : 'Beginner'),
    }))
  },

  async addSkill(name: string, category: 'Programming' | 'Web' | 'Database' | 'Cloud & Tools' | 'Core CS', proficiency: 'Beginner' | 'Intermediate' | 'Advanced'): Promise<SkillItem> {
    const response = await apiClient.post<any>('/students/me/skills', {
      name: name.trim(),
      skill_name: name.trim(),
      category,
      proficiency,
    })
    const s = response.data
    return {
      id: String(s.id),
      name: s.name || s.skill_name || name.trim(),
      category: (s.category as any) || category,
      proficiency: (s.proficiency as any) || proficiency,
    }
  },

  async deleteSkill(id: string): Promise<void> {
    await apiClient.delete(`/students/me/skills/${id}`)
  },

  async getProjects(): Promise<ProjectItem[]> {
    const response = await apiClient.get<any[]>('/students/me/projects')
    return response.data.map((p) => ({
      id: String(p.id),
      title: p.title,
      category: p.category || 'Engineering',
      tech_stack: typeof p.tech_stack === 'string'
        ? p.tech_stack.split(',').map((s: string) => s.trim()).filter(Boolean)
        : (p.tech_stack || []),
      description: p.description || '',
      github_url: p.github_url,
      live_url: p.live_url,
      completed_date: p.completed_date || '',
    }))
  },

  async createProject(project: Omit<ProjectItem, 'id'>): Promise<ProjectItem> {
    const response = await apiClient.post<any>('/students/me/projects', {
      title: project.title,
      category: project.category,
      tech_stack: Array.isArray(project.tech_stack) ? project.tech_stack.join(', ') : project.tech_stack,
      description: project.description,
      github_url: project.github_url,
      live_url: project.live_url,
      completed_date: project.completed_date,
    })
    const p = response.data
    return {
      id: String(p.id),
      title: p.title,
      category: p.category,
      tech_stack: typeof p.tech_stack === 'string'
        ? p.tech_stack.split(',').map((s: string) => s.trim()).filter(Boolean)
        : [],
      description: p.description,
      github_url: p.github_url,
      live_url: p.live_url,
      completed_date: p.completed_date,
    }
  },

  async deleteProject(id: string): Promise<void> {
    await apiClient.delete(`/students/me/projects/${id}`)
  },

  async getActivities(): Promise<ActivityItem[]> {
    const response = await apiClient.get<any[]>('/students/me/activities')
    return response.data.map((a) => ({
      id: String(a.id),
      type: a.activity_type || 'Extracurricular',
      title: a.title,
      organization: a.organization || '',
      duration: a.duration || '',
      description: a.description || '',
    }))
  },

  async createActivity(activity: Omit<ActivityItem, 'id'>): Promise<ActivityItem> {
    const response = await apiClient.post<any>('/students/me/activities', {
      activity_type: activity.type,
      title: activity.title,
      organization: activity.organization,
      duration: activity.duration,
      description: activity.description,
    })
    const a = response.data
    return {
      id: String(a.id),
      type: a.activity_type,
      title: a.title,
      organization: a.organization,
      duration: a.duration,
      description: a.description,
    }
  },

  async deleteActivity(id: string): Promise<void> {
    await apiClient.delete(`/students/me/activities/${id}`)
  },

  async getPredictionHistory(): Promise<PredictionHistoryItem[]> {
    const response = await apiClient.get<any[]>('/students/me/history')
    return response.data.map((h) => ({
      id: String(h.id),
      date: h.created_at ? new Date(h.created_at).toLocaleString() : '',
      cgpa: h.cgpa || 0,
      backlogs: h.backlogs || 0,
      skills_count: h.skills_count || 0,
      internships: h.internships || 0,
      work_experience: !!h.work_experience,
      status: 'Demo',
      model_version: h.model_version || 'v2.0',
      note: h.predicted_outcome || '',
    }))
  },
}
