import type React from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from '@/components/layout/AppShell'
import { useAuth } from '@/stores/auth'
import { Dashboard } from '@/pages/Dashboard'
import { MatrixAdmin } from '@/pages/MatrixAdmin'
import { OrganizationUsers } from '@/pages/OrganizationUsers'
import { AssetsVulnerabilities } from '@/pages/AssetsVulnerabilities'
import { WorkflowReports } from '@/pages/WorkflowReports'
import { Login } from '@/pages/Login'

function Protected({ children }: { children: React.ReactNode }) {
  const { user, token, loading } = useAuth()
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-950 text-sm text-slate-300">
        正在恢复安全会话…
      </div>
    )
  }
  if (!user || !token) return <Navigate to="/login" replace />
  return <AppShell>{children}</AppShell>
}

export function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/dashboard" element={<Protected><Dashboard /></Protected>} />
        <Route path="/matrix" element={<Protected><MatrixAdmin /></Protected>} />
        <Route path="/organization" element={<Protected><OrganizationUsers /></Protected>} />
        <Route path="/assets" element={<Protected><AssetsVulnerabilities /></Protected>} />
        <Route path="/workflow" element={<Protected><WorkflowReports /></Protected>} />
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
