export interface User {
  id: number
  email: string
  full_name: string
  role: 'student' | 'admin' | 'tpo'
  is_active: boolean
  department?: string
  roll_number?: string
  avatar_url?: string
}

export interface StudentProfile {
  id: number
  user_id: number
  full_name: string
  email: string
  roll_number: string
  gender: string
  department: string
  batch: string
  phone?: string
  address?: string
  created_at?: string
  profile_completion_status?: string
  latest_prediction_probability?: number | null
  latest_predicted_outcome?: string | null
  latest_prediction_date?: string | null
  model_version?: string | null
  ssc_percentage: number
  hsc_percentage: number
  degree_percentage: number
  degree_type: string
  cgpa: number
  backlogs: number
  work_experience: boolean
  internships_count: number
  etest_percentage: number
  communication_score: number
  placement_status: 'Placed' | 'Not Placed' | 'In Process' | 'Eligible'
  company?: string
  package_lpa?: number
}

export interface StudentDossier {
  profile: StudentProfile
  academics: AcademicRecord | null
  skills: SkillItem[]
  projects: ProjectItem[]
  internships: {
    id: number
    title: string
    organization: string
    duration?: string
    description?: string
  }[]
  activities: ActivityItem[]
  predictions: {
    id: number
    student_profile_id?: number
    user_id?: number
    predicted_outcome: string
    placement_probability?: number | null
    input_features?: string
    shap_explanation?: string
    model_version?: string | null
    created_at?: string
  }[]
  latest_prediction?: {
    id: number
    predicted_outcome: string
    placement_probability?: number | null
    model_version?: string | null
    input_features?: any
    shap_explanation?: any
    created_at?: string
  } | null
  placement_outcome?: {
    id: number
    company: string
    package_lpa: number
    role_title?: string
    offer_date?: string
    status: string
  } | null
}

export interface AcademicRecord {
  ssc_percentage: number
  ssc_board: string
  hsc_percentage: number
  hsc_board: string
  hsc_stream: string
  degree_percentage: number
  degree_type: string
  current_cgpa: number
  active_backlogs: number
  history_backlogs: number
  aptitude_score: number
  communication_rating: number
}

export interface SkillItem {
  id: string
  name: string
  category: 'Programming' | 'Web' | 'Database' | 'Cloud & Tools' | 'Core CS'
  proficiency: 'Beginner' | 'Intermediate' | 'Advanced'
}

export interface ProjectItem {
  id: string
  title: string
  category: string
  tech_stack: string[]
  description: string
  github_url?: string
  live_url?: string
  completed_date: string
}

export interface ActivityItem {
  id: string
  type: 'Internship' | 'Certification' | 'Extracurricular' | 'Leadership'
  title: string
  organization: string
  duration: string
  description: string
  certificate_url?: string
}

export interface PredictionHistoryItem {
  id: string
  date: string
  cgpa: number
  backlogs: number
  skills_count: number
  internships: number
  work_experience: boolean
  status: 'Placeholder' | 'Demo'
  model_version: string
  note: string
}

export interface AdminKpis {
  total_registered: number
  eligible_candidates: number
  actual_placed: number
  placement_rate: number
  average_package_lpa: number
  companies_visited: number
}

export interface DepartmentPlacementStat {
  department: string
  total: number
  placed: number
  predicted_eligible: number
}

export interface BatchPlacementStat {
  year: string
  placed: number
  total: number
  rate: number
}

export interface AuthTokens {
  access_token: string
  token_type: string
}

export interface ModelMetricComparison {
  name: string
  accuracy: number
  precision: number
  recall: number
  f1_score: number
  roc_auc: number
  is_active: boolean
  type: string
}

export interface FeaturePerformanceScoreItem {
  feature: string
  label: string
  raw_value?: string | number | null
  raw_display: string
  score?: number | null
  status: 'Strong' | 'Moderate' | 'Needs Improvement' | 'Categorical' | 'Unavailable'
  color: 'green' | 'amber' | 'red' | 'gray'
  is_scorable: boolean
  explanation: string
}

export interface ShapContributionItem {
  feature: string
  label?: string
  value?: string | number | null
  contribution: number
  direction?: 'positive' | 'negative'
  feature_score?: number | null
  explanation?: string
}

export interface RecommendationItem {
  feature?: string
  title: string
  area: string
  suggestion: string
  message: string
  priority: 'high' | 'medium' | 'low'
}

export interface PredictionResult {
  id: number
  prediction_id?: number
  model_version: string
  model_name: string
  predicted_outcome: 'Placed' | 'Not Placed'
  predicted_class?: string
  placement_probability: number
  estimated_probability?: number
  decision_threshold: number
  explanation_status: 'available' | 'unavailable'
  shap_contributions: ShapContributionItem[]
  feature_scores?: FeaturePerformanceScoreItem[]
  recommendations: RecommendationItem[]
  created_at: string
}

export interface GlobalShapSummary {
  model_version: string
  model_name: string
  algorithm: string
  decision_threshold: number
  brier_score: number
  test_metrics: Record<string, any>
  global_importance: {
    feature: string
    label: string
    importance: number
    impact: string
  }[]
  confusion_matrix: {
    tp: number
    fp: number
    fn: number
    tn: number
  }
}
