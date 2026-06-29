import { createContext, useState, useEffect, useContext } from 'react'
import axios from 'axios'

const AuthContext = createContext()

const formatApiError = (data, fallback) => {
  if (!data) {
    return fallback
  }

  if (typeof data === 'string') {
    return data
  }

  if (data.error) {
    return Array.isArray(data.error) ? data.error.join(' ') : data.error
  }

  if (data.detail) {
    return Array.isArray(data.detail) ? data.detail.join(' ') : data.detail
  }

  if (data.non_field_errors) {
    return data.non_field_errors.join(' ')
  }

  if (typeof data === 'object') {
    const messages = Object.entries(data)
      .map(([field, value]) => {
        const message = Array.isArray(value) ? value.join(' ') : value
        return `${field}: ${message}`
      })
      .filter(Boolean)

    if (messages.length > 0) {
      return messages.join(' ')
    }
  }

  return fallback
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  // Helper function to get cookie value
  const getCookie = (name) => {
    let cookieValue = null
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';')
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim()
        if (cookie.substring(0, name.length + 1) === (name + '=')) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1))
          break
        }
      }
    }
    return cookieValue
  }

  // Configure axios defaults
  axios.defaults.withCredentials = true
  
  // Set up axios interceptor to include CSRF token in requests
  axios.interceptors.request.use(
    (config) => {
      const csrftoken = getCookie('csrftoken')
      if (csrftoken) {
        config.headers['X-CSRFToken'] = csrftoken
      }
      return config
    },
    (error) => {
      return Promise.reject(error)
    }
  )

  useEffect(() => {
    // Check if user is logged in
    checkAuth()
  }, [])

  const checkAuth = async () => {
    try {
      const response = await axios.get('/api/auth/me/')
      setUser(response.data)
      return response.data
    } catch (error) {
      setUser(null)
      return null
    } finally {
      setLoading(false)
    }
  }

  const login = async (username, password) => {
    try {
      const response = await axios.post('/api/auth/login/', { username, password })
      setUser(response.data.user)
      return { success: true }
    } catch (error) {
      return {
        success: false,
        error: formatApiError(error.response?.data, 'Login failed')
      }
    }
  }

  const signup = async (userData) => {
    try {
      const formData = new FormData()
      Object.keys(userData).forEach(key => {
        if (userData[key] !== null && userData[key] !== undefined) {
          formData.append(key, userData[key])
        }
      })

      const response = await axios.post('/api/auth/register/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      setUser(response.data.user)
      return { success: true }
    } catch (error) {
      return {
        success: false,
        error: formatApiError(error.response?.data, 'Signup failed')
      }
    }
  }

  const logout = async () => {
    try {
      await axios.post('/api/auth/logout/')
      setUser(null)
    } catch (error) {
      console.error('Logout error:', error)
    }
  }

  const value = {
    user,
    loading,
    login,
    signup,
    logout,
    checkAuth
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
