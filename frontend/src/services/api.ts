import axios, { AxiosInstance, AxiosError } from 'axios'
import type { DataProvider } from '@refinedev/core'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1'

export const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
})

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    const message = (error.response?.data as { message?: string })?.message || error.message
    return Promise.reject(new Error(message))
  }
)

export const dataProvider: DataProvider = {
  getList: async ({ resource }) => {
    const response = await apiClient.get(`/${resource}`)
    return {
      data: response.data,
      total: response.data.length,
    }
  },

  getOne: async ({ resource, id }) => {
    const response = await apiClient.get(`/${resource}/${id}`)
    return {
      data: response.data,
    }
  },

  create: async ({ resource, variables }) => {
    const { name, ...data } = variables as { name: string; [key: string]: unknown }
    const response = await apiClient.put(`/${resource}/${name}`, data)
    return {
      data: response.data,
    }
  },

  update: async ({ resource, id, variables }) => {
    const response = await apiClient.put(`/${resource}/${id}`, variables)
    return {
      data: response.data,
    }
  },

  deleteOne: async ({ resource, id }) => {
    await apiClient.delete(`/${resource}/${id}`)
    return {
      data: { id } as { id: string | number },
    }
  },

  getApiUrl: () => API_BASE_URL,
}
