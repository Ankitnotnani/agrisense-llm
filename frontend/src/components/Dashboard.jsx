import { useEffect, useRef, useState } from 'react'
import { getAdvisory, getHealth } from '../api'
import AdvisoryCard from './AdvisoryCard'
import { LeafIcon, SproutIcon, ChatIcon, FieldIcon, InfoIcon, LogoutIcon } from '../icons'
import LangSwitch from './LangSwitch'
import { t } from '../i18n'

const CROPS = ['rice', 'wheat', 'maize', 'sugarcane', 'cotton', 'soybean', 'groundnut', 'mustard',
  'chickpea', 'pigeon pea', 'lentil', 'potato', 'onion', 'tomato', 'brinjal', 'okra', 'cabbage',
  'cauliflower', 'banana', 'mango', 'citrus', 'apple', 'millets', 'barley', 'sunflower']
const STATES = ['Uttar Pradesh', 'Uttarakhand', 'Punjab', 'Haryana', 'Madhya Pradesh', 'Bihar',
  'West Bengal', 'Maharashtra', 'Gujarat', 'Rajasthan', 'Karnataka', 'Andhra Pradesh', 'Telangana',
  'Tamil Nadu', 'Kerala', 'Odisha', 'Assam', 'Chhattisgarh', 'Jharkhand', 'Himachal Pradesh']
const SOILS = ['alluvial', 'black', 'red', 'laterite', 'sandy', 'loamy', 'clayey', 'silt loam',
  'sandy loam', 'saline-alkaline']
const STAGES = ['land preparation', 'sowing', 'germination', 'seedling', 'vegetative', 'tillering',
  'flowering', 'fruit/pod setting', 'grain filling', 'maturity']
const WEATHER = ['normal rainfall', 'heavy rainfall', 'dry spell', 'high temperature',
  'low temperature / frost risk']
const IRRIGATION = ['rainfed', 'limited irrigation', 'adequate irrigation', 'drip irrigation', 'unknown']

const MODEL_CONFIGS = [
  { id: 'M1', label: 'Base Llama', rag: false, finetuned: false },
  { id: 'M2', label: 'Fine-tuned', rag: false, finetuned: true },
  { id: 'M3', label: 'Base + RAG', rag: true, finetuned: false },
  { id: 'M4', label: 'Fine-tuned + RAG', rag: true, finetuned: true },
]

function Select({ label, value, onChange, options, placeholder }) {
  return (
    <label className="field">
      <span>{label}</span>
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        <option value="">{placeholder}</option>
        {options.map((o) => (
          <option key={o} value={o}>{o}</option>
        ))}
      </select>
    </label>
  )
}

export default function Dashboard({ user, onLogout, lang, setLang }) {
  const [form, setForm] = useState({
    crop: '', state: '', soil_type: '', growth_stage: '', weather: '', irrigation: '',
  })
  const [question, setQuestion] = useState('')
  const [configId, setConfigId] = useState('M3')
  const [health, setHealth] = useState(null)
  const [healthError, setHealthError] = useState(false)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [listening, setListening] = useState(false)
  const recogRef = useRef(null)

  useEffect(() => {
    getHealth()
      .then((h) => { setHealth(h); setHealthError(false) })
      .catch(() => setHealthError(true))
  }, [])

  const set = (k) => (v) => setForm((f) => ({ ...f, [k]: v }))
  const chosen = MODEL_CONFIGS.find((c) => c.id === configId)
  const finetunedAvailable = !!(health && health.finetuned_adapter)

  const hour = new Date().getHours()
  const greeting = hour < 12 ? t(lang, 'goodMorning') : hour < 17 ? t(lang, 'goodAfternoon') : t(lang, 'goodEvening')

  const startVoice = () => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SR) {
      setError(t(lang, 'micUnsupported'))
      return
    }
    if (listening && recogRef.current) {
      recogRef.current.stop()
      return
    }
    setError('')
    const recog = new SR()
    recogRef.current = recog
    recog.lang = lang === 'hi' ? 'hi-IN' : 'en-IN'
    recog.interimResults = false
    recog.maxAlternatives = 1
    recog.onresult = (e) => {
      const text = e.results[0][0].transcript
      setQuestion((q) => (q ? `${q.trim()} ${text}` : text))
    }
    recog.onerror = (e) => {
      setListening(false)
      if (e.error === 'not-allowed' || e.error === 'service-not-allowed') {
        setError(t(lang, 'micDenied'))
      } else if (e.error !== 'aborted' && e.error !== 'no-speech') {
        setError(t(lang, 'micUnsupported'))
      }
    }
    recog.onend = () => setListening(false)
    try {
      recog.start()
      setListening(true)
    } catch (_) {
      setListening(false)
      setError(t(lang, 'micUnsupported'))
    }
  }

  const submit = async (e) => {
    if (e) e.preventDefault()
    setError('')
    if (!form.crop || !form.state) {
      setError(t(lang, 'errCropState'))
      return
    }
    if (question.trim().length < 3) {
      setError(t(lang, 'errQuestion'))
      return
    }
    if (chosen.finetuned && !finetunedAvailable) {
      setError(t(lang, 'errAdapter'))
      return
    }
    setLoading(true)
    setResult(null)
    try {
      const res = await getAdvisory({
        context: {
          crop: form.crop,
          state: form.state,
          soil_type: form.soil_type || null,
          growth_stage: form.growth_stage || null,
          weather: form.weather || null,
          irrigation: form.irrigation || null,
        },
        question: question.trim(),
        rag_enabled: chosen.rag,
        language: lang,
      })
      setResult(res)
    } catch (err) {
      setError(err.message || t(lang, 'errBackend'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="dash">
      <div className="glow-field"><div className="lobe-left" /></div>

      <nav className="rail">
        <div className="rail-tile logo rise d1" title="AgriSense-LLM"><LeafIcon /></div>
        <div className="rail-tile active rise d2" title={t(lang, 'crumbAdvisory')}><ChatIcon /></div>
        <div className="rail-tile rise d3" title={t(lang, 'farmProfile')}><FieldIcon /></div>
        <div className="rail-tile rise d4" title="About the models"><InfoIcon /></div>
        <div className="rail-spacer" />
        <div className="rail-tile rise d5" title="Logout" onClick={onLogout}><LogoutIcon /></div>
      </nav>

      <div className="dash-body">
        <header className="topbar rise d1">
          <div className="crumbs">{t(lang, 'crumbHome')} <b>›</b> {t(lang, 'crumbAdvisory')}</div>
          <div className="topbar-right">
            <LangSwitch lang={lang} setLang={setLang} />
            <div className="status-pill">
              <span className={`status-dot ${healthError ? 'down' : health ? 'up' : ''}`} />
              {healthError ? t(lang, 'backendOffline') : health ? `${t(lang, 'backendOnline')} · ${health.provider}` : t(lang, 'checkingBackend')}
            </div>
            <div className="avatar" title={user.name}>{user.name.charAt(0).toUpperCase()}</div>
          </div>
        </header>

        <main className="hero">
          <div className="orb-wrap orb-anim">
            <div className={`orb ${loading ? 'loading' : ''}`}><div className="orb-core" /></div>
          </div>
          <div className="greeting rise d1">{greeting}, {user.name.split(' ')[0]}</div>
          <h1 className="headline rise d2">{t(lang, 'headline')}</h1>
          <p className="subline rise d3">{t(lang, 'subline')}</p>

          <div className="composer rise d3">
            <div className="composer-inner">
              <div className="composer-row">
                <textarea
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder={t(lang, 'askPlaceholder')}
                  onKeyDown={(e) => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) submit() }}
                />
                <button
                  type="button"
                  className={`mic-btn ${listening ? 'listening' : ''}`}
                  title={t(lang, 'micTitle')}
                  onClick={startVoice}
                >
                  {listening ? '◉' : '🎙'}
                </button>
              </div>
              {listening && <div className="mic-hint">{t(lang, 'listening')}</div>}
              <div className="composer-actions">
                <div className="segmented" title="Model configuration from the evaluation plan">
                  {MODEL_CONFIGS.map((c) => {
                    const disabled = c.finetuned && !finetunedAvailable
                    return (
                      <button
                        type="button"
                        key={c.id}
                        className={configId === c.id ? 'active' : ''}
                        disabled={disabled}
                        title={disabled ? `${c.label} - needs the trained QLoRA adapter (run the Colab notebook)` : c.label}
                        onClick={() => setConfigId(c.id)}
                      >
                        {c.id}
                      </button>
                    )
                  })}
                </div>
                <button className="btn-primary" onClick={submit} disabled={loading}>
                  {loading ? t(lang, 'thinking') : t(lang, 'getAdvisory')}
                </button>
              </div>
            </div>
          </div>
          <div className="composer-hint rise d4" style={{ marginTop: 10 }}>
            {chosen.label}{chosen.finetuned && !finetunedAvailable ? t(lang, 'adapterNotLoaded') : ''} · {t(lang, 'ctrlEnter')}
          </div>

          <div className="section-label rise d4">{t(lang, 'farmProfile')}</div>
          <div className="profile-grid rise d4">
            <Select label={t(lang, 'crop')} value={form.crop} onChange={set('crop')} options={CROPS} placeholder={t(lang, 'select')} />
            <Select label={t(lang, 'state')} value={form.state} onChange={set('state')} options={STATES} placeholder={t(lang, 'select')} />
            <Select label={t(lang, 'soilType')} value={form.soil_type} onChange={set('soil_type')} options={SOILS} placeholder={t(lang, 'select')} />
            <Select label={t(lang, 'growthStage')} value={form.growth_stage} onChange={set('growth_stage')} options={STAGES} placeholder={t(lang, 'select')} />
            <Select label={t(lang, 'weather')} value={form.weather} onChange={set('weather')} options={WEATHER} placeholder={t(lang, 'select')} />
            <Select label={t(lang, 'irrigation')} value={form.irrigation} onChange={set('irrigation')} options={IRRIGATION} placeholder={t(lang, 'select')} />
          </div>

          {!result && !loading && (
            <div className="quick-prompts rise d5">
              {t(lang, 'quickPrompts').map((q) => (
                <button key={q} className="chip" onClick={() => setQuestion(q)}>{q}</button>
              ))}
            </div>
          )}

          {error && <div className="form-error" style={{ width: '100%', marginTop: 18 }}>{error}</div>}

          {loading && (
            <div className="loading-box">
              <p>{t(lang, 'loadingText')}</p>
            </div>
          )}

          {!loading && !result && !error && (
            <div className="empty-box rise d5">
              <p>{t(lang, 'emptyA')} <b>{t(lang, 'getAdvisory')}</b>.</p>
              <p className="empty-sub">{t(lang, 'emptyB')}</p>
            </div>
          )}

          {!loading && result && (
            <div className="result rise">
              <AdvisoryCard data={result} lang={lang} />
            </div>
          )}
        </main>
      </div>
    </div>
  )
}
