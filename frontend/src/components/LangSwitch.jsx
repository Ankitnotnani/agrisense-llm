export default function LangSwitch({ lang, setLang }) {
  return (
    <div className="lang-switch" title="Language / भाषा">
      <button
        type="button"
        className={lang === 'en' ? 'active' : ''}
        onClick={() => setLang('en')}
      >
        EN
      </button>
      <button
        type="button"
        className={lang === 'hi' ? 'active' : ''}
        onClick={() => setLang('hi')}
      >
        हिंदी
      </button>
    </div>
  )
}
