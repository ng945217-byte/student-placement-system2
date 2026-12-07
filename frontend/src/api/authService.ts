import apiClient from './client'
import type { User } from '../types'

export interface LoginCredentials {
  email: string
  password: string
}

export interface RegisterPayload {
  full_name: string
  email: string
  password: string
  department?: string
  roll_number?: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}

export const DEMO_STUDENT: User = {
  id: 2,
  email: 'student.demo@university.edu',
  full_name: 'Aarav Sharma',
  role: 'student',
  is_active: true,
  department: 'Computer Science & Engineering',
  roll_number: 'CS2026042',
}

export const DEMO_ADMIN: User = {
  id: 1,
  email: 'admin.tpo@university.edu',
  full_name: 'Dr. Meera Iyer (TPO Head)',
  role: 'admin',
  is_active: true,
  department: 'Training & Placement Cell',
}

export const authService = {
  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    const response = await apiClient.post<any>('/auth/login', credentials)

    const data = response.data
    // Backend returns TokenResponse: { access_token, token_type, user: UserResponse }
    const rawUser = data.user || data
    const user: User = {
      id: rawUser.id || rawUser.user_id || 1,
      email: rawUser.email || '',
      full_name: rawUser.full_name || rawUser.name || 'Candidate',
      role: rawUser.role || 'student',
      is_active: rawUser.is_active ?? true,
      department: rawUser.department,
      roll_number: rawUser.roll_number,
    }

    return {
      access_token: data.access_token,
      token_type: data.token_type || 'bearer',
      user,
    }
  },

  async register(payload: RegisterPayload): Promise<{ message: string; user: User }> {
    const response = await apiClient.post<{
      id: number
      email: string
      full_name: string
      role: 'student' | 'admin'
      is_active: boolean
    }>('/auth/register', {
      email: payload.email,
      password: payload.password,
      full_name: payload.full_name,
      role: 'student',
      department: payload.department,
      roll_number: payload.roll_number,
    })

    const data = response.data
    return {
      message: 'Account registered successfully. You can now log in.',
      user: {
        id: data.id,
        email: data.email,
        full_name: data.full_name,
        role: 'student',
        is_active: data.is_active,
        department: payload.department,
        roll_number: payload.roll_number,
      },
    }
  },

  async logout(): Promise<void> {
    try {
      await apiClient.post('/auth/logout')
    } catch {
      // Ignore network errors on logout
    } finally {
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
    }
  },

  async getMe(): Promise<User> {
    const response = await apiClient.get<User>('/auth/me')
    return response.data
  },

  async changePassword(currentPassword: string, newPassword: string): Promise<{ message: string }> {
    const response = await apiClient.post<{ message: string }>('/auth/change-password', {
      current_password: currentPassword,
      new_password: newPassword,
    })
    return response.data
  },
}
