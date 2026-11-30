import { useAuth } from '@/stores/auth'

export function usePermissions() {
  const { user, can } = useAuth()
  const codes = user?.permissions ?? []
  const nodes = user?.operation_nodes ?? []

  return {
    can,
    canAny: (...items: string[]) => items.some((item) => codes.includes(item)),
    canNode: (node: string) => nodes.includes(node),
    dataScope: user?.data_scope ?? 'assigned_only',
    roles: user?.roles ?? [],
    isThreeRole: Boolean(user?.is_three_role),
    threeRoleCode: user?.three_role_code ?? null,
  }
}
