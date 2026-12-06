import { useState } from 'react'
import Landing from './components/Landing'
import Login from './components/Login'
import Dashboard from './components/Dashboard'

export default function App() {
  const [user, setUser] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('agrisense_user')) || null
    } catch (_) {
      return null
    }
  })
  const [view, setView] = useState('landing') // landing | login
  const [lang, setLangState] = useState(() => localStorage.getItem('agrisense_lang') || 'en')

  const setLang = (l) => {
    localStorage.setItem('agrisense_lang', l)
    setLangState(l)
  }

  const handleLogin = (u) => {
    localStorage.setItem('agrisense_user', JSON.stringify(u))
    setUser(u)
  }

  const handleLogout = () => {
    localStorage.removeItem('agrisense_user')
    setUser(null)
    setView('landing')
  }

  if (user) return <Dashboard user={user} onLogout={handleLogout} lang={lang} setLang={setLang} />
  if (view === 'login') {
    return <Login onLogin={handleLogin} onBack={() => setView('landing')} lang={lang} setLang={setLang} />
  }
  return <Landing onEnter={() => setView('login')} lang={lang} setLang={setLang} />
}
