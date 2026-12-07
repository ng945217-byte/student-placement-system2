import apiClient from './client'
import type { PredictionResult, GlobalShapSummary } from '../types'

export interface PredictionPayload {
  gender: string
  ssc_p: number
  ssc_b?: string
  hsc_p: number
  hsc_b?: string
  hsc_s?: string
  degree_p: number
  degree_t?: string
  workex: string
  etest_p: number
  specialisation?: string
  mba_p: number
  // Optional profile tracking fields
  cgpa?: number
  active_backlogs?: number
  internships_count?: number
}

export interface PredictionHistoryRecord {
  id: number
  prediction_id?: number
  predicted_outcome: string
  predicted_class?: string
  placement_probability: number
  estimated_probability?: number
  decision_threshold?: number
  model_version?: string
  created_at: string
}

export interface AdminPredictionAuditRow {
  id: number
  student_id?: number | null
  student_name: string
  roll_number: string
  department: string
  predicted_outcome: string
  placement_probability: number
  actual_outcome: string
  model_version: string
  created_at: string
}

export const predictionService = {
  async submitPrediction(payload: PredictionPayload): Promise<PredictionResult> {
    const response = await apiClient.post<PredictionResult>('/predictions', payload)
    return response.data
  },

  async getHistory(): Promise<PredictionHistoryRecord[]> {
    const response = await apiClient.get<PredictionHistoryRecord[]>('/predictions/history')
    return response.data
  },

  async getPrediction(id: number | string): Promise<PredictionResult> {
    const response = await apiClient.get<PredictionResult>(`/predictions/${id}`)
    return response.data
  },

  async getAdminPredictions(params?: {
    search?: string
    limit?: number
    offset?: number
  }): Promise<AdminPredictionAuditRow[]> {
    const response = await apiClient.get<AdminPredictionAuditRow[]>('/admin/predictions', { params })
    return response.data
  },

  async getGlobalShapSummary(): Promise<GlobalShapSummary> {
    const response = await apiClient.get<GlobalShapSummary>('/admin/shap-summary')
    return response.data
  },
}
