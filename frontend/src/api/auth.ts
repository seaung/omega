import { get, post } from './client'

export interface CurrentUser {
  id: number
  username: string
  nickname: string
  department_id: number | null
  roles: string[]
  permissions: string[]
  operation_nodes: string[]
  data_scope: string
  is_three_role: boolean
  three_role_code: string | null
}

export interface LoginResponse {
  access_token: string
  token_type: string
  expires_in: number
  user: CurrentUser
}

export function login(username: string, password: string, useLdap = false) {
  return post<LoginResponse>('/auth/login', { username, password, use_ldap: useLdap })
}

export function fetchCurrentUser() {
  return get<CurrentUser>('/auth/me')
}
