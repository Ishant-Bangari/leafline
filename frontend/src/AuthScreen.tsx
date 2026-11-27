import { FormEvent, useState } from 'react'
import { Account, apiRequest } from './api'
import './auth.css'

export default function AuthScreen({ onAuthenticated }: { onAuthenticated: (account: Account) => void }) {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault(); setBusy(true); setError('')
    try {
      const account = await apiRequest<Account>(mode === 'login' ? '/api/auth/login' : '/api/auth/register', {
        method: 'POST', body: JSON.stringify({ ...(mode === 'register' ? { full_name: fullName.trim() } : {}), email: email.trim(), password }),
      })
      onAuthenticated(account)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not reach the server. Start the backend and try again.')
    } finally { setBusy(false) }
  }

  return <main className="auth-screen"><section className="auth-story"><a className="auth-brand" href="#home"><span className="auth-leaf"><img src="/leafline-mark.svg" alt=""/></span> leafline<span>.</span></a><div className="auth-story-copy"><span className="auth-overline">A LITTLE CARE GOES A LONG WAY</span><h1>Grow with<br/><em>confidence.</em></h1><p>Keep your plants close, understand what they need, and take the next step with care.</p><div className="auth-story-note"><span>✦</span><p>“Healthy fields start with noticing the little things.”</p></div></div><span className="auth-ornament auth-ornament-one"/><span className="auth-ornament auth-ornament-two"/><span className="auth-story-foot">YOUR FIELD COMPANION</span></section>
    <section className="auth-form-side"><form className="auth-form" onSubmit={submit}><div className="auth-mobile-brand"><span className="auth-leaf"><img src="/leafline-mark.svg" alt=""/></span> leafline<span>.</span></div><div className="auth-form-heading"><span className="auth-overline">{mode === 'login' ? 'WELCOME BACK' : 'START YOUR GROWING JOURNEY'}</span><h2>{mode === 'login' ? 'Sign in to Leafline' : 'Create your account'}</h2><p>{mode === 'login' ? 'Your field notes are right where you left them.' : 'A few details and your growing space is ready.'}</p></div>
      {mode === 'register' && <label className="auth-field">Your name<input value={fullName} onChange={e => setFullName(e.target.value)} autoComplete="name" placeholder="e.g. Ravi Kumar" required minLength={2} maxLength={80}/></label>}
      <label className="auth-field">Email address<input type="email" value={email} onChange={e => setEmail(e.target.value)} autoComplete="email" placeholder="you@example.com" required maxLength={254}/></label>
      <label className="auth-field">Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} autoComplete={mode === 'login' ? 'current-password' : 'new-password'} placeholder={mode === 'login' ? 'Enter your password' : 'At least 8 characters'} required minLength={mode === 'register' ? 8 : 1} maxLength={128}/></label>
      {error && <div className="auth-error" role="alert">{error}</div>}
      <button className="auth-submit" type="submit" disabled={busy}>{busy ? 'Please wait…' : mode === 'login' ? 'Sign in' : 'Create account'} <span>→</span></button>
      <p className="auth-switch">{mode === 'login' ? 'New to Leafline?' : 'Already have an account?'} <button type="button" onClick={() => { setMode(mode === 'login' ? 'register' : 'login'); setError('') }}>{mode === 'login' ? 'Create an account' : 'Sign in'}</button></p>
      <p className="auth-privacy">Your password is stored as a secure hash. Leafline never saves it as plain text.</p>
    </form></section></main>
}
