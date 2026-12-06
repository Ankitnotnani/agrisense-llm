import { CheckIcon, BulbIcon, BookIcon, ArrowIcon, ShieldIcon } from '../icons'
import { t } from '../i18n'

const CONFIDENCE_CLASS = { High: 'conf-high', Moderate: 'conf-mod', Low: 'conf-low' }

export default function AdvisoryCard({ data, lang = 'en' }) {
  return (
    <div className="advisory">
      <div className="result-head">
        <span className={`badge ${CONFIDENCE_CLASS[data.confidence] || 'conf-low'}`}>
          {data.confidence} {t(lang, 'confidence')}
        </span>
        <span className="model-tag">{data.model_config_used}</span>
      </div>

      {data.fallback_used && (
        <div className="fallback-note">
          {t(lang, 'fallbackNote')}
        </div>
      )}

      <div className="cards">
        <div className="card wide rise d1">
          <h3><CheckIcon /> {t(lang, 'rec')}</h3>
          <p>{data.recommendation}</p>
        </div>

        <div className="card rise d2">
          <h3><BulbIcon /> {t(lang, 'whyFits')}</h3>
          <p>{data.explanation}</p>
        </div>

        <div className="card rise d3">
          <h3><ArrowIcon /> {t(lang, 'nextAction')}</h3>
          <p>{data.next_action}</p>
        </div>

        <div className="card wide rise d4">
          <h3><BookIcon /> {t(lang, 'evidenceSources')}</h3>
          {data.evidence && data.evidence.length > 0 ? (
            <ul className="evidence-list">
              {data.evidence.map((e, i) => (
                <li key={i}>
                  <div className="ev-title">
                    {e.title}
                    <span className="ev-score">{t(lang, 'relevance')} {(e.score * 100).toFixed(0)}%</span>
                  </div>
                  <div className="ev-bar"><i style={{ width: `${Math.min(100, e.score * 100)}%` }} /></div>
                  <div className="ev-excerpt">{e.excerpt}</div>
                  <a className="ev-src" href={e.source_url} target="_blank" rel="noreferrer">
                    {e.source_family}
                  </a>
                </li>
              ))}
            </ul>
          ) : (
            <p className="ev-none">
              {t(lang, 'noEvidence')}
            </p>
          )}
          {lang === 'hi' && (
            <p className="ev-none" style={{ marginTop: 10 }}>{t(lang, 'evidenceNote')}</p>
          )}
        </div>

        <div className="card wide safety rise d5">
          <h3><ShieldIcon /> {t(lang, 'safetyNote')}</h3>
          <p>{data.safety_note}</p>
        </div>
      </div>
    </div>
  )
}
