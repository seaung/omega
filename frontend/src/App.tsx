import { AuthProvider } from '@/stores/auth'
import { ToastProvider } from '@/stores/toast'
import { AppRouter } from '@/router'

export default function App() {
  return (
    <AuthProvider>
      <ToastProvider>
        <AppRouter />
      </ToastProvider>
    </AuthProvider>
  )
}
