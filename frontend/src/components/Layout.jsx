import { NavLink, Outlet } from 'react-router'
import { useAuth } from '../auth/AuthContext.jsx'
import { Button } from './ui.jsx'

const links = [
  { to: '/', label: 'Journal' },
  { to: '/habits', label: 'Habits' },
]

export default function Layout() {
  const { user, logout, logoutEverywhere } = useAuth()

  return (
    <div className="flex min-h-screen flex-col bg-stone-50 text-stone-800">
      <header className="border-b border-stone-200 bg-white">
        <div className="mx-auto flex max-w-5xl items-center gap-6 px-4 py-3">
          <span className="font-semibold">Clarity Journal</span>
          <nav className="flex gap-1">
            {links.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                end
                className={({ isActive }) =>
                  `rounded-lg px-3 py-1.5 text-sm ${isActive ? 'bg-stone-100 font-medium' : 'text-stone-600'}`
                }
              >
                {link.label}
              </NavLink>
            ))}
          </nav>
          <div className="ml-auto flex items-center gap-2 text-sm">
            <span className="text-stone-500">{user.display_name}</span>
            <Button variant="ghost" onClick={logout}>
              Log out
            </Button>
            <Button variant="ghost" onClick={logoutEverywhere} title="End every session, on every device">
              Log out everywhere
            </Button>
          </div>
        </div>
      </header>
      <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-8">
        <Outlet />
      </main>
      <footer className="py-6 text-center text-xs text-stone-400">Not a substitute for professional help.</footer>
    </div>
  )
}
