import { useState } from 'react'
import { LeafIcon } from '../icons'
import SporeField from './SporeField'
import LangSwitch from './LangSwitch'
import { t } from '../i18n'

export default function Login({ onLogin, onBack, lang, setLang }) {
  const [name, setName] = useState('')
  const [phone, setPhone] = useState('')
  const [error, setError] = useState('')

  const submit = (e) => {
    e.preventDefault()
    if (name.trim().length < 2) {
      setError(t(lang, 'errName'))
      return
    }
    if (!/^\d{10}$/.test(phone.trim())) {
      setError(t(lang, 'errPhone'))
      return
    }
    onLogin({ name: name.trim(), phone: phone.trim() })
  }

  return (
    <div className="login-page">
      <div className="glow-field"><div className="lobe-left" /></div>
      <SporeField density={55} />
      <div className="login-lang">
        <LangSwitch lang={lang} setLang={setLang} />
      </div>
      <div className="login-card rise">
        <div className="brand">
          <div className="brand-mark"><LeafIcon /></div>
          <h1>AgriSense-LLM</h1>
          <p className="brand-sub">{t(lang, 'loginSub')}</p>
        </div>
        <form onSubmit={submit} className="login-form">
          <label>
            {t(lang, 'fullName')}
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder={t(lang, 'namePlaceholder')}
              autoFocus
            />
          </label>
          <label>
            {t(lang, 'mobile')}
            <input
              type="tel"
              value={phone}
              onChange={(e) => setPhone(e.target.value.replace(/\D/g, '').slice(0, 10))}
              placeholder={t(lang, 'phonePlaceholder')}
            />
          </label>
          {error && <div className="form-error">{error}</div>}
          <button type="submit" className="btn-primary btn-block">{t(lang, 'loginBtn')}</button>
        </form>
        <p className="login-note">
          {t(lang, 'loginNote')}
        </p>
      </div>
      <div className="login-footer">
        {onBack && <button className="btn-ghost" style={{ marginRight: 12 }} onClick={onBack}>{t(lang, 'back')}</button>}
        UPES DEHRADUN · CSE AIML · MAJOR PROJECT
      </div>
    </div>
  )
}
