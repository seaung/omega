import axios, { type AxiosRequestConfig } from 'axios'

const client = axios.create({
  baseURL: '/api/v1',
  timeout: 20000,
})

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('omega_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

client.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API request failed', error?.response?.data ?? error?.message)
    return Promise.reject(error)
  },
)

export async function request<T>(config: AxiosRequestConfig): Promise<T> {
  const response = await client.request(config)
  return response.data?.data ?? response.data
}

export function get<T>(url: string, params?: Record<string, unknown>) {
  return request<T>({ method: 'GET', url, params })
}

export function post<T>(url: string, data?: unknown) {
  return request<T>({ method: 'POST', url, data })
}

export function put<T>(url: string, data?: unknown) {
  return request<T>({ method: 'PUT', url, data })
}

export function remove<T>(url: string) {
  return request<T>({ method: 'DELETE', url })
}

export default client
