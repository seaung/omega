import React, { useState } from 'react'
import { Sidebar } from './Sidebar'
import { Topbar } from './Topbar'
import { Statusbar } from './Statusbar'

export function AppShell({ children }: { children: React.ReactNode }) {
  const [collapsed, setCollapsed] = useState(false)

  return (
    <div className="min-h-screen bg-transparent">
      <Topbar collapsed={collapsed} onToggle={() => setCollapsed((value) => !value)} />
      <Sidebar collapsed={collapsed} />
      <main
        className={`min-h-screen px-6 pb-16 pt-[76px] transition-all duration-300 ${
          collapsed ? 'pl-[92px]' : 'pl-[272px]'
        }`}
      >
        <div className="mx-auto max-w-[1600px] space-y-6">{children}</div>
      </main>
      <Statusbar />
    </div>
  )
}
