import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { AuthState } from '../types'

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      user: null,
      isAuthenticated: false,
      setAuth: (token, user) => {
        localStorage.setItem('sf_token', token)
        set({ token, user, isAuthenticated: true })
      },
      clearAuth: () => {
        localStorage.removeItem('sf_token')
        set({ token: null, user: null, isAuthenticated: false })
      },
    }),
    { name: 'sf-auth' },
  ),
)
