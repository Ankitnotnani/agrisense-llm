import { useRef } from 'react'
import SporeField from './SporeField'
import { LeafIcon, CheckIcon, BulbIcon, BookIcon, ArrowIcon, ShieldIcon, SproutIcon } from '../icons'
import { useScrollProgress, useInView, useCountUp, useTilt } from '../hooks'
import LangSwitch from './LangSwitch'
import { t } from '../i18n'

const PIPELINE_KEYS = [
  { icon: SproutIcon, title: 'pipe1t', text: 'pipe1x' },
  { icon: BookIcon, title: 'pipe2t', text: 'pipe2x' },
  { icon: BulbIcon, title: 'pipe3t', text: 'pipe3x' },
  { icon: ShieldIcon, title: 'pipe4t', text: 'pipe4x' },
]

function Stat({ target, suffix, label, active }) {
  const v = useCountUp(target, active)
  return (
    <div className="stat">
      <div className="stat-num">{v.toLocaleString('en-IN')}{suffix}</div>
      <div className="stat-label">{label}</div>
    </div>
  )
}

function TiltCard({ icon: Icon, title, text, delay }) {
  const ref = useTilt(10)
  return (
    <div ref={ref} className="pipe-card tilt" style={{ transitionDelay: `${delay}ms` }}>
      <div className="pipe-icon"><Icon /></div>
      <h4>{title}</h4>
      <p>{text}</p>
    </div>
  )
}

export default function Landing({ onEnter, lang, setLang }) {
  const pinnedRef = useRef(null)
  const progress = useScrollProgress(pinnedRef)

  const statsRef = useRef(null)
  const statsInView = useInView(statsRef, 0.4)

  const pipeRef = useRef(null)
  const pipeInView = useInView(pipeRef, 0.2)

  const previewTilt = useTilt(6)

  const words = t(lang, 'problemText').split(' ')
  const revealed = Math.floor(progress * words.length * 1.15)

  return (
    <div className="landing">
      <div className="glow-field"><div className="lobe-left" /></div>

      {/* fixed nav */}
      <nav className="land-nav">
        <div className="land-brand">
          <span className="land-leaf"><LeafIcon /></span>
          <span>AgriSense-LLM</span>
        </div>
        <div className="land-nav-right">
          <LangSwitch lang={lang} setLang={setLang} />
          <span className="mono-label hide-mobile">UPES · CSE AIML</span>
          <button className="btn-primary btn-sm" onClick={onEnter}>{t(lang, 'openApp')}</button>
        </div>
      </nav>

      {/* hero */}
      <header className="land-hero">
        <SporeField density={80} />
        <div className="hero-orb-wrap">
          <div className="hero-orb"><div className="orb-core" /></div>
        </div>
        <div className="land-hero-text">
          <div className="chip-lime rise d1">{t(lang, 'badge')}</div>
          <h1 className="rise d2">{t(lang, 'heroTitleA')}<br />{t(lang, 'heroTitleB')}</h1>
          <p className="rise d3">
            {t(lang, 'heroSub')}
          </p>
          <div className="land-cta rise d4">
            <button className="btn-primary" onClick={onEnter}>{t(lang, 'openApp')}</button>
            <a className="btn-ghost" href="#story">{t(lang, 'howItWorks')}</a>
          </div>
        </div>
        <div className="scroll-hint"><span /></div>
      </header>

      {/* pinned word-reveal story */}
      <section id="story" className="pinned-story" ref={pinnedRef}>
        <div className="pinned-inner">
          <SporeField density={40} />
          <div className="mono-label" style={{ marginBottom: 22 }}>{t(lang, 'theProblem')}</div>
          <p className="story-para">
            {words.map((w, i) => (
              <span key={i} className={i < revealed ? 'w-on' : 'w-off'}>{w} </span>
            ))}
          </p>
        </div>
      </section>

      {/* stats */}
      <section className="land-section" ref={statsRef}>
        <div className="mono-label" style={{ marginBottom: 26 }}>{t(lang, 'dataFoundation')}</div>
        <div className={`stats-grid ${statsInView ? 'in' : ''}`}>
          <Stat target={500000} suffix="" label={t(lang, 'statRecords')} active={statsInView} />
          <Stat target={25} suffix="" label={t(lang, 'statCrops')} active={statsInView} />
          <Stat target={20} suffix="" label={t(lang, 'statStates')} active={statsInView} />
          <Stat target={10} suffix="" label={t(lang, 'statIntents')} active={statsInView} />
        </div>
        <div className="chip-row">
          <span className="chip-lime sm">ICAR</span>
          <span className="chip-lime sm">FAO / FAOSTAT</span>
          <span className="chip-lime sm">DATA.GOV.IN</span>
          <span className="chip-lime sm">IMD AGRO-ADVISORIES</span>
        </div>
      </section>

      {/* pipeline */}
      <section className="land-section" ref={pipeRef}>
        <div className="mono-label" style={{ marginBottom: 26 }}>{t(lang, 'howBuilt')}</div>
        <div className={`pipe-grid ${pipeInView ? 'in' : ''}`}>
          {PIPELINE_KEYS.map((p, i) => (
            <TiltCard key={p.title} icon={p.icon} title={t(lang, p.title)} text={t(lang, p.text)} delay={i * 120} />
          ))}
        </div>
      </section>

      {/* advisory preview */}
      <section className="land-section">
        <div className="mono-label" style={{ marginBottom: 26 }}>{t(lang, 'previewKicker')}</div>
        <div ref={previewTilt} className="preview-card tilt">
          <div className="preview-head">
            <span className="badge conf-high">High confidence</span>
            <span className="model-tag">{t(lang, 'previewTag')}</span>
          </div>
          <div className="preview-block"><CheckIcon /><div><b>{t(lang, 'rec')}</b><p>Drain excess water within 24 hours and skip the next irrigation - the soil is already saturated after heavy rain.</p></div></div>
          <div className="preview-block"><BulbIcon /><div><b>{t(lang, 'why')}</b><p>Rice at the vegetative stage tolerates shallow water, but waterlogging starves roots of oxygen and invites fungal disease.</p></div></div>
          <div className="preview-block"><BookIcon /><div><b>{t(lang, 'evidence')}</b><p>Rice Crop Management Guide · ICAR agro-advisories <span className="ev-score">{t(lang, 'relevance')} 92%</span></p></div></div>
          <div className="preview-block"><ArrowIcon /><div><b>{t(lang, 'nextAction')}</b><p>Check field drainage this morning and scout for leaf spots in 2-3 days.</p></div></div>
          <div className="preview-block safety"><ShieldIcon /><div><b>{t(lang, 'safetyNote')}</b><p>General guidance. For exact doses, consult your local Krishi Vigyan Kendra.</p></div></div>
        </div>
        <div className="land-cta" style={{ marginTop: 34 }}>
          <button className="btn-primary" onClick={onEnter}>{t(lang, 'tryLive')}</button>
        </div>
      </section>

      <footer className="land-footer">
        <div className="land-brand"><span className="land-leaf"><LeafIcon /></span><span>AgriSense-LLM</span></div>
        <p>Ankit Notnani · Abhishree Panwar · Kshaunish Singh · Chaitanya Gaur — Mentor: Mr. Aryan Gupta</p>
        <p className="mono-label">UPES DEHRADUN · SCHOOL OF COMPUTER SCIENCE · B.TECH CSE (AIML)</p>
      </footer>
    </div>
  )
}
