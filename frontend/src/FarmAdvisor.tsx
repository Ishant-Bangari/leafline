import { FormEvent, useEffect, useRef, useState } from 'react'
import { AdvisorReply, AdvisorWeather, apiRequest, FarmProfile, DiagnosisChatHandoff, AdvisorDiagnosisContext } from './api'

const cropOptions = ['Cotton', 'Soybean', 'Rice', 'Wheat', 'Sorghum', 'Pearl millet', 'Chickpea', 'Onion', 'Sugarcane', 'Tomato', 'Potato']
type ChatTurn = { question: string; reply: AdvisorReply; scan?: { crop: string; condition: string; score: number } }

function prettyName(value: string) {
  return value.trim().replace(/\b\w/g, letter => letter.toUpperCase())
}

function replyModeLabel(mode: string) {
  if (mode === 'gemini') return 'Gemini AI-assisted · check local recommendations · chat is not saved'
  if (mode === 'huggingface') return 'Hugging Face AI-assisted · check local recommendations · chat is not saved'
  return 'Rules-based guidance · chat is not saved'
}

function sourceSectionLabel(mode: string) {
  return mode === 'rules-based' ? 'Trusted sources' : 'Official references'
}

function officialStateName(value: string) {
  const trimmed = value.trim()
  const aliases: Record<string, string> = { uttrakhand: 'Uttarakhand', uttaranchal: 'Uttarakhand' }
  return aliases[trimmed.toLowerCase()] ?? prettyName(trimmed)
}

export default function FarmAdvisor({ weather, initialCase, onInitialCaseSent }: {
  weather: AdvisorWeather
  initialCase: DiagnosisChatHandoff | null
  onInitialCaseSent: () => void
}) {
  const [profile, setProfile] = useState<FarmProfile>({ state: 'Maharashtra', district: '', crops: [], language: 'en', soil_type: '', irrigation: '' })
  const [question, setQuestion] = useState('')
  const [turns, setTurns] = useState<ChatTurn[]>([])
  const [busy, setBusy] = useState(false)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [retryCase, setRetryCase] = useState<DiagnosisChatHandoff | null>(null)
  const chatTurnsRef = useRef<HTMLDivElement>(null)
  const submittedCaseRef = useRef<number | null>(null)

  useEffect(() => {
    apiRequest<FarmProfile>('/api/advisor/profile').then(setProfile).catch(() => setError('Could not load your farm profile.'))
  }, [])

  useEffect(() => {
    const chatTurns = chatTurnsRef.current
    if (chatTurns) chatTurns.scrollTo({ top: chatTurns.scrollHeight, behavior: 'smooth' })
  }, [turns, busy, error])

  const update = (key: keyof FarmProfile, value: string) => setProfile(current => ({ ...current, [key]: value }))
  const toggleCrop = (crop: string) => setProfile(current => ({
    ...current,
    crops: current.crops.includes(crop) ? current.crops.filter(item => item !== crop) : [...current.crops, crop],
  }))

  const saveProfile = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault(); setSaving(true); setMessage(''); setError('')
    try {
      const saved = await apiRequest<FarmProfile>('/api/advisor/profile', { method: 'PUT', body: JSON.stringify(profile) })
      setProfile(saved); setMessage(profile.language === 'hi' ? 'खेत की जानकारी सहेजी गई।' : 'Farm profile saved.')
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not save your farm profile.') }
    finally { setSaving(false) }
  }

  const ask = async (text = question, caseToSend: DiagnosisChatHandoff | null = null) => {
    const prompt = text.trim()
    if (prompt.length < 2 || busy) return
    setBusy(true); setError(''); setQuestion('')
    try {
      const chatPayload = {
        message: prompt,
        language: profile.language,
        crop: caseToSend?.diagnosis.crop ?? profile.crops[0] ?? '',
        weather,
        context: turns.slice(-6).map(turn => ({ question: turn.question, answer: turn.reply.answer })),
        case_diagnosis: caseToSend ? {
          crop: caseToSend.diagnosis.crop,
          condition: caseToSend.diagnosis.condition,
          label: caseToSend.diagnosis.label,
          score: caseToSend.diagnosis.score,
          healthy: caseToSend.diagnosis.healthy,
          uncertain: caseToSend.diagnosis.uncertain,
          top_predictions: caseToSend.diagnosis.top_predictions,
          precautions: caseToSend.diagnosis.precautions,
          disclaimer: caseToSend.diagnosis.disclaimer,
        } satisfies AdvisorDiagnosisContext : null,
      }
      const reply = await apiRequest<AdvisorReply>('/api/advisor/chat', {
        method: 'POST',
        body: JSON.stringify(chatPayload),
      })
      setTurns(current => [...current, {
        question: prompt,
        reply,
        ...(caseToSend ? { scan: { crop: caseToSend.diagnosis.crop, condition: caseToSend.diagnosis.condition, score: caseToSend.diagnosis.score } } : {}),
      }])
      setRetryCase(null)
      if (caseToSend) onInitialCaseSent()
    } catch (reason) {
      setQuestion(prompt)
      if (caseToSend) setRetryCase(caseToSend)
      setError(reason instanceof Error ? reason.message : 'Could not get a reply just now. Your question is still here; please try again.')
    }
    finally { setBusy(false) }
  }

  useEffect(() => {
    if (!initialCase || submittedCaseRef.current === initialCase.id) return
    submittedCaseRef.current = initialCase.id
    const diagnosis = initialCase.diagnosis
    const firstMessage = 'Can you explain this plant scan, including possible causes and symptoms I should check, and suggest safe next steps?'
    void ask(firstMessage, initialCase)
  }, [initialCase?.id])

  const hindi = profile.language === 'hi'
  const suggestions = hindi
    ? ['अगले 5 दिनों के मौसम में खेत पर क्या ध्यान दूँ?', 'मेरी फसल के पत्तों पर धब्बे हैं, पहले क्या जाँचूँ?', 'अगली फसल चुनने से पहले क्या जानकारी चाहिए?']
    : ['What should I watch for in the next 5 days?', 'My crop has leaf spots. What should I check first?', 'What should I consider before choosing my next crop?']

  return <section className="farm-advisor-page">
    <div className="advisor-hero">
      <div><span className="advisor-kicker">FIELD NOTES · {weather.place || profile.district || profile.state}</span>
        <h2>{hindi ? 'आपके खेत के लिए सलाह' : 'A practical guide for your farm'}</h2>
        <p>{hindi ? 'मौसम, आपकी फसल और स्थानीय कृषि सलाह को एक जगह देखें।' : 'Bring your forecast, crops, and trusted local guidance together.'}</p>
      </div>
      <div className="advisor-mode"><span className="advisor-live-dot"/> FARM ADVISER · SOURCED GUIDANCE</div>
    </div>

    <div className="advisor-layout">
      <section className="advisor-card adviser-chat">
        <div className="advisor-card-head"><div><span className="advisor-eyebrow">LEAFLINE FIELD ADVISER</span><h3>{hindi ? 'आज मैं किस तरह मदद करूँ?' : 'What can I help with today?'}</h3></div>
          <label className="language-picker"><span className="sr-only">Language</span><select value={profile.language} onChange={event => update('language', event.target.value)}><option value="en">English</option><option value="hi">हिन्दी</option></select></label>
        </div>
        <div className="chat-context"><span>{weather.place ? `Weather: ${weather.place}` : 'Weather: add a location in the top bar'}</span><span>{profile.crops.length ? `Crops: ${profile.crops.slice(0, 2).join(', ')}${profile.crops.length > 2 ? ` +${profile.crops.length - 2}` : ''}` : 'Add your crops in farm profile'}</span></div>
        <div className="chat-turns" aria-live="polite" ref={chatTurnsRef}>
          {turns.length === 0 ? <div className="chat-welcome"><span className="chat-leaf">✳</span><strong>{hindi ? 'फसल और मौसम के बारे में पूछें' : 'Ask about crops, symptoms, or weather'}</strong><p>{hindi ? 'सवाल पूछें और आपको काम के अगले कदम तथा भरोसेमंद स्रोत मिलेंगे।' : 'Get useful next steps with links to trusted agricultural sources.'}</p></div> : turns.map((turn, index) => <article className="chat-turn" key={`${index}-${turn.question}`}>
            <div className="farmer-question">{turn.question}{turn.scan && <span className="chat-scan-context">Plant scan: {turn.scan.crop} - {turn.scan.condition} ({Math.round(turn.scan.score * 100)}% score)</span>}</div><div className="adviser-answer"><p className="adviser-prose">{turn.reply.answer}</p>{turn.reply.actions.length > 0 && <><strong>{hindi ? 'अगले कदम' : 'Practical next steps'}</strong><ul>{turn.reply.actions.map((action, actionIndex) => <li key={`${index}-${actionIndex}`}>{action}</li>)}</ul></>}{turn.reply.sources.length > 0 && <><strong>{sourceSectionLabel(turn.reply.mode)}</strong><div className="source-links">{turn.reply.sources.map(source => <a key={source.url} href={source.url} target="_blank" rel="noreferrer"><span>{source.title}</span><small>{source.publisher} ↗</small></a>)}</div></>}<small className="answer-mode">{replyModeLabel(turn.reply.mode)}</small></div>
          </article>)}
          {busy && <div className="advisor-thinking"><span/> {hindi ? 'सलाह तैयार हो रही है…' : 'Preparing guidance…'}</div>}
        </div>
        <div className="prompt-chips">{suggestions.map(suggestion => <button key={suggestion} onClick={() => void ask(suggestion)}>{suggestion}</button>)}</div>
        <form className="advisor-input" onSubmit={event => { event.preventDefault(); void ask() }}><input value={question} onChange={event => setQuestion(event.target.value)} placeholder={hindi ? 'अपने खेत के बारे में पूछें…' : 'Ask about your field…'} maxLength={1200} aria-label="Ask the farm adviser"/><button className="primary-button" disabled={busy || question.trim().length < 2}>{busy ? '…' : (hindi ? 'पूछें' : 'Ask')} <span aria-hidden="true">↑</span></button></form>
        {error && <div className="advisor-error" role="alert">{error}{retryCase && <button type="button" onClick={() => void ask(question || 'Please review the attached plant scan and give safe next steps.', retryCase)}>Retry scan question</button>}</div>}
        <p className="advisor-disclaimer">{hindi ? 'यह शुरुआती, सामान्य मार्गदर्शन है। रोग की पुष्टि और उपचार से पहले स्थानीय कृषि विशेषज्ञ से बात करें।' : 'This is general, early guidance. Confirm diagnosis and treatment with a local agriculture expert.'}</p>
      </section>

      <aside className="advisor-side">
        <form className="advisor-card farm-profile-form" onSubmit={saveProfile}>
          <div className="advisor-eyebrow">YOUR FARM PROFILE</div><h3>{hindi ? 'आपका खेत' : 'Tell us about your farm'}</h3><p>Saved to your account. You can change it anytime.</p>
          <label>State<input value={profile.state} onChange={event => update('state', event.target.value)} required maxLength={80}/></label>
          <label>District<input value={profile.district} onChange={event => update('district', event.target.value)} maxLength={80} placeholder="e.g. Nashik"/></label>
          <fieldset><legend>Main crops</legend><div className="crop-select-list">{cropOptions.map(crop => <button type="button" key={crop} className={profile.crops.includes(crop) ? 'crop-selected' : ''} onClick={() => toggleCrop(crop)}>{profile.crops.includes(crop) && <span>✓ </span>}{crop}</button>)}</div></fieldset>
          <div className="profile-field-row"><label>Soil (optional)<select value={profile.soil_type} onChange={event => update('soil_type', event.target.value)}><option value="">Not sure</option><option value="black">Black</option><option value="alluvial">Alluvial</option><option value="red">Red</option><option value="sandy">Sandy</option><option value="other">Other</option></select></label><label>Water (optional)<select value={profile.irrigation} onChange={event => update('irrigation', event.target.value)}><option value="">Select</option><option value="rainfed">Rain-fed</option><option value="canal">Canal</option><option value="well">Well / borewell</option><option value="drip">Drip / sprinkler</option></select></label></div>
          <button className="save-farm-profile" type="submit" disabled={saving}>{saving ? 'Saving…' : 'Save farm profile'}</button>
          {message && <div className="profile-saved" role="status">{message}</div>}
        </form>
        <div className="advisor-card official-sources"><div className="advisor-eyebrow">LOCAL KNOWLEDGE</div><h3>Check the latest advice</h3><p>Weather and crop guidance can change. See the newest local bulletin before making a field decision.</p>{profile.district.trim() && <a href={`https://imdagrimet.gov.in/Services/DistrictBulletin.php?district=${encodeURIComponent(prettyName(profile.district))}&language=English&state=${encodeURIComponent(officialStateName(profile.state))}`} target="_blank" rel="noreferrer">IMD district bulletin · {prettyName(profile.district)} ↗</a>}<a href="https://imdagrimet.gov.in/cropAdvisory_3.php" target="_blank" rel="noreferrer">IMD crop advisories ↗</a>{officialStateName(profile.state) === 'Maharashtra' && <a href="https://mpkv.ac.in/Research/ResearchTechRecomm" target="_blank" rel="noreferrer">MPKV Maharashtra crop recommendations ↗</a>}<a href="https://icar.org.in/farmers-corner" target="_blank" rel="noreferrer">ICAR Farmers Corner ↗</a></div>
      </aside>
    </div>
  </section>
}
