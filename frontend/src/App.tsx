import { ChangeEvent, DragEvent, FormEvent, useEffect, useRef, useState } from 'react'
import AuthScreen from './AuthScreen'
import FarmAdvisor from './FarmAdvisor'
import { Account, AdvisorReply, apiRequest, DiagnosisChatHandoff, DiagnosisResult, PlantRecord } from './api'

type IconName = 'grid' | 'scan' | 'leaf' | 'book' | 'settings' | 'help' | 'bell' | 'chevron' | 'sun' | 'droplet' | 'wind' | 'camera' | 'upload' | 'arrow' | 'clock' | 'check' | 'alert' | 'close' | 'plus' | 'spark' | 'shield'

function Icon({ name, size = 18 }: { name: IconName; size?: number }) {
  const common = { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 1.8, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const, 'aria-hidden': true as const }
  const paths: Record<IconName, React.ReactNode> = {
    grid: <><rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/></>,
    scan: <><path d="M4 8V5a1 1 0 0 1 1-1h3M16 4h3a1 1 0 0 1 1 1v3M20 16v3a1 1 0 0 1-1 1h-3M8 20H5a1 1 0 0 1-1-1v-3"/><path d="M8 12h8M12 8v8"/></>,
    leaf: <><path d="M20 4c-7 0-13 2-13 9a7 7 0 0 0 7 7c7 0 9-7 6-16Z"/><path d="M4 21c3-6 7-9 13-12"/></>,
    book: <><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v17H6.5A2.5 2.5 0 0 1 4 17.5z"/><path d="M4 17.5A2.5 2.5 0 0 1 6.5 15H20M8 7h7"/></>,
    settings: <><circle cx="12" cy="12" r="3"/><path d="m19.4 15 .1.1 1 1.7-1.7 2.9-2-.5a8 8 0 0 1-1.5.9l-.4 2h-3.4l-.4-2a8 8 0 0 1-1.5-.9l-2 .5-1.7-2.9 1-1.7a7 7 0 0 1 0-1.8l-1-1.7 1.7-2.9 2 .5a8 8 0 0 1 1.5-.9l.4-2h3.4l.4 2a8 8 0 0 1 1.5.9l2-.5 1.7 2.9-1 1.7a7 7 0 0 1 0 1.8Z" transform="translate(-1 -1) scale(.92)"/></>,
    help: <><circle cx="12" cy="12" r="9"/><path d="M9.6 9a2.5 2.5 0 1 1 4.4 1.6c-1 1.1-2 1.3-2 3M12 17h.01"/></>,
    bell: <><path d="M18 9a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9"/><path d="M10 21h4"/></>,
    chevron: <path d="m9 18 6-6-6-6"/>, sun: <><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></>,
    droplet: <path d="M12 22a7 7 0 0 0 7-7c0-4-7-13-7-13S5 11 5 15a7 7 0 0 0 7 7Z"/>, wind: <><path d="M3 8h12a3 3 0 1 0-3-3"/><path d="M2 12h17a3 3 0 1 1-3 3"/><path d="M4 16h5a2 2 0 1 1-2 2"/></>,
    camera: <><path d="M14 5h-4L8 7H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3z"/><circle cx="12" cy="13" r="3"/></>,
    upload: <><path d="M12 16V4m-4 4 4-4 4 4"/><path d="M20 16v3a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-3"/></>,
    arrow: <><path d="M5 12h14m-6-6 6 6-6 6"/></>, clock: <><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></>, check: <path d="m5 12 4 4L19 6"/>,
    alert: <><path d="M12 3 2.8 19a1.5 1.5 0 0 0 1.3 2.2h15.8a1.5 1.5 0 0 0 1.3-2.2L12 3Z"/><path d="M12 9v4m0 4h.01"/></>, close: <path d="m18 6-12 12M6 6l12 12"/>, plus: <path d="M12 5v14m-7-7h14"/>, spark: <><path d="m12 3 1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3Z"/><path d="m19 16 .8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8L19 16Z"/></>,
    shield: <><path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z"/><path d="m9 12 2 2 4-4"/></>
  }
  return <svg {...common}>{paths[name]}</svg>
}

const navItems: { icon: IconName; label: string }[] = [
  { icon: 'grid', label: 'Overview' }, { icon: 'spark', label: 'Farm advisor' }, { icon: 'scan', label: 'Plant scan' },
  { icon: 'leaf', label: 'My plants' }, { icon: 'book', label: 'Plant guide' },
]

type Place = { id?: number; name: string; latitude: number; longitude: number; country?: string; admin1?: string }
type Weather = {
  current: { temperature_2m: number; relative_humidity_2m: number; wind_speed_10m: number; weather_code: number }
  daily: { time: string[]; temperature_2m_max: number[]; temperature_2m_min: number[]; precipitation_sum: number[]; precipitation_probability_max: number[]; weather_code: number[] }
}

function weatherDescription(code: number) {
  if (code === 0) return 'Clear'
  if ([1, 2].includes(code)) return 'Partly cloudy'
  if (code === 3) return 'Overcast'
  if ([45, 48].includes(code)) return 'Fog'
  if ([51, 53, 55, 56, 57].includes(code)) return 'Drizzle'
  if ([61, 63, 65, 66, 67, 80, 81, 82].includes(code)) return 'Rain showers'
  if ([71, 73, 75, 77, 85, 86].includes(code)) return 'Snow'
  if ([95, 96, 99].includes(code)) return 'Thunderstorm'
  return 'Conditions unavailable'
}

function dayLabel(date: string, index: number) {
  if (index === 0) return 'Today'
  return new Intl.DateTimeFormat('en', { weekday: 'short', timeZone: 'UTC' }).format(new Date(`${date}T12:00:00Z`))
}

function App() {
  const [account, setAccount] = useState<Account | null>(null)
  const [authChecking, setAuthChecking] = useState(true)
  const [plants, setPlants] = useState<PlantRecord[]>([])
  const [plantName, setPlantName] = useState('')
  const [plantCrop, setPlantCrop] = useState('Tomato')
  const [profileName, setProfileName] = useState('')
  const [notificationsOpen, setNotificationsOpen] = useState(false)
  const [pageMessage, setPageMessage] = useState('')
  const [activeNav, setActiveNav] = useState('Overview')
  const [image, setImage] = useState<string | null>(null)
  const [imageFile, setImageFile] = useState<File | null>(null)
  const [fileName, setFileName] = useState('')
  const [diagnosis, setDiagnosis] = useState<DiagnosisResult | null>(null)
  const [advisorHandoff, setAdvisorHandoff] = useState<DiagnosisChatHandoff | null>(null)
  const [analyzing, setAnalyzing] = useState(false)
  const [dragging, setDragging] = useState(false)
  const [notice, setNotice] = useState('')
  const [weather, setWeather] = useState<Weather | null>(null)
  const [place, setPlace] = useState<Place | null>(null)
  const [locationOpen, setLocationOpen] = useState(false)
  const [locationQuery, setLocationQuery] = useState('')
  const [placeMatches, setPlaceMatches] = useState<Place[]>([])
  const [weatherLoading, setWeatherLoading] = useState(false)
  const [weatherError, setWeatherError] = useState('')
  const [fieldBriefing, setFieldBriefing] = useState<AdvisorReply | null>(null)
  const [briefingLoading, setBriefingLoading] = useState(false)
  const [cameraOpen, setCameraOpen] = useState(false)
  const [cameraStream, setCameraStream] = useState<MediaStream | null>(null)
  const diagnosisRequestRef = useRef(0)
  const fileRef = useRef<HTMLInputElement>(null)
  const cameraFileRef = useRef<HTMLInputElement>(null)
  const videoRef = useRef<HTMLVideoElement>(null)
  const locationControlRef = useRef<HTMLDivElement>(null)
  const today = new Intl.DateTimeFormat('en-IN', { weekday: 'long', day: 'numeric', month: 'long' }).format(new Date())

  const openLocationPicker = () => {
    setWeatherError('')
    setLocationOpen(true)
    requestAnimationFrame(() => locationControlRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }))
  }

  const openMyPlants = () => {
    setActiveNav('My plants')
    requestAnimationFrame(() => window.scrollTo({ top: 0, behavior: 'smooth' }))
  }

  useEffect(() => {
    apiRequest<Account>('/api/auth/me')
      .then(setAccount)
      .catch(() => setAccount(null))
      .finally(() => setAuthChecking(false))
  }, [])

  useEffect(() => {
    if (!account) { setPlants([]); return }
    setProfileName(account.full_name)
    apiRequest<PlantRecord[]>('/api/plants').then(setPlants).catch(() => setPlants([]))
  }, [account?.id])

  useEffect(() => {
    if (!account || !weather || !place) { setFieldBriefing(null); return }
    setBriefingLoading(true)
    const query = new URLSearchParams({
      place: place.name,
      temperature_c: String(weather.current.temperature_2m),
      humidity_pct: String(weather.current.relative_humidity_2m),
      wind_kmh: String(weather.current.wind_speed_10m),
      rain_probability: String(Math.max(...weather.daily.precipitation_probability_max)),
    })
    apiRequest<AdvisorReply>(`/api/advisor/briefing?${query}`)
      .then(setFieldBriefing).catch(() => setFieldBriefing(null)).finally(() => setBriefingLoading(false))
  }, [account?.id, weather, place])

  useEffect(() => {
    if (cameraOpen && cameraStream && videoRef.current) {
      videoRef.current.srcObject = cameraStream
      void videoRef.current.play().catch(() => undefined)
    }
  }, [cameraOpen, cameraStream])

  useEffect(() => () => cameraStream?.getTracks().forEach(track => track.stop()), [cameraStream])

  const acceptFile = (file?: File) => {
    if (!file) return
    if (!['image/jpeg', 'image/png'].includes(file.type)) { setNotice('Please choose a JPG or PNG image.'); return }
    if (file.size > 10 * 1024 * 1024) { setNotice('This photo is larger than 10 MB. Please choose a smaller image.'); return }
    diagnosisRequestRef.current += 1
    setAnalyzing(false)
    if (image) URL.revokeObjectURL(image)
    setImage(URL.createObjectURL(file)); setImageFile(file); setFileName(file.name); setDiagnosis(null); setNotice('')
    if (fileRef.current) fileRef.current.value = ''
    if (cameraFileRef.current) cameraFileRef.current.value = ''
  }
  const onFileChange = (event: ChangeEvent<HTMLInputElement>) => acceptFile(event.target.files?.[0])
  const onDrop = (event: DragEvent<HTMLDivElement>) => { event.preventDefault(); setDragging(false); acceptFile(event.dataTransfer.files[0]) }
  const scanAgain = () => { diagnosisRequestRef.current += 1; setAnalyzing(false); if (image) URL.revokeObjectURL(image); setImage(null); setImageFile(null); setFileName(''); setDiagnosis(null); setAdvisorHandoff(null); setNotice(''); if (fileRef.current) fileRef.current.value = '' }
  const askFarmAdvisorAboutScan = () => {
    if (!diagnosis) return
    setAdvisorHandoff({ id: Date.now(), diagnosis })
    setActiveNav('Farm advisor')
  }
  const analyzeImage = async () => {
    if (!imageFile || analyzing) return
    const requestId = ++diagnosisRequestRef.current
    setAnalyzing(true); setNotice('')
    try {
      const formData = new FormData()
      formData.append('image', imageFile)
      const result = await apiRequest<DiagnosisResult>('/api/diagnose', { method: 'POST', body: formData })
      if (diagnosisRequestRef.current === requestId) setDiagnosis(result)
    } catch (error) {
      if (diagnosisRequestRef.current === requestId) setNotice(error instanceof Error ? error.message : 'Could not analyze this photo. Please try again.')
    } finally { if (diagnosisRequestRef.current === requestId) setAnalyzing(false) }
  }
  const openCamera = async () => {
    setNotice('')
    if (!navigator.mediaDevices?.getUserMedia) {
      // getUserMedia requires HTTPS on phones. The file capture input lets mobile
      // browsers launch the native camera even when this page is served over HTTP.
      cameraFileRef.current?.click()
      return
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' } }, audio: false })
      setCameraStream(stream); setCameraOpen(true)
    } catch {
      setNotice('Camera access was blocked or unavailable. Allow camera permission in your browser, or choose Upload photo instead.')
    }
  }
  const closeCamera = () => {
    cameraStream?.getTracks().forEach(track => track.stop())
    setCameraStream(null); setCameraOpen(false)
  }
  const capturePhoto = () => {
    const video = videoRef.current
    if (!video || !video.videoWidth || !video.videoHeight) { setNotice('The camera is still starting. Please try again in a moment.'); return }
    const canvas = document.createElement('canvas')
    canvas.width = video.videoWidth; canvas.height = video.videoHeight
    const context = canvas.getContext('2d')
    if (!context) { setNotice('Could not capture this photo. Please try again.'); return }
    context.drawImage(video, 0, 0, canvas.width, canvas.height)
    canvas.toBlob(blob => {
      if (!blob) { setNotice('Could not capture this photo. Please try again.'); return }
      acceptFile(new File([blob], `leaf-photo-${Date.now()}.jpg`, { type: 'image/jpeg' }))
      closeCamera()
    }, 'image/jpeg', 0.92)
  }
  const signOut = async () => {
    try { await apiRequest<void>('/api/auth/logout', { method: 'POST' }) } catch { /* Clear the local view even if the server is unavailable. */ }
    scanAgain(); setWeather(null); setPlace(null); setAccount(null); setActiveNav('Overview'); setPageMessage('')
  }
  const saveProfile = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault(); setPageMessage('')
    try {
      const updated = await apiRequest<Account>('/api/auth/profile', { method: 'PATCH', body: JSON.stringify({ full_name: profileName.trim() }) })
      setAccount(updated); setProfileName(updated.full_name); setPageMessage('Your name was updated.')
    } catch (error) { setPageMessage(error instanceof Error ? error.message : 'Could not update your profile.') }
  }
  const addPlant = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault(); setPageMessage('')
    try {
      const created = await apiRequest<PlantRecord>('/api/plants', { method: 'POST', body: JSON.stringify({ name: plantName.trim(), crop: plantCrop }) })
      setPlants(current => [created, ...current]); setPlantName(''); setPageMessage('Plant added to your growing space.')
    } catch (error) { setPageMessage(error instanceof Error ? error.message : 'Could not add the plant.') }
  }
  const removePlant = async (plant: PlantRecord) => {
    setPageMessage('')
    try {
      await apiRequest<void>(`/api/plants/${plant.id}`, { method: 'DELETE' })
      setPlants(current => current.filter(item => item.id !== plant.id)); setPageMessage(`${plant.name} was removed.`)
    } catch (error) { setPageMessage(error instanceof Error ? error.message : 'Could not remove the plant.') }
  }

  if (authChecking) return <main className="auth-loading"><span className="brand-icon"><img src="/leafline-mark.svg" alt=""/></span><p>Preparing your growing space…</p></main>
  if (!account) return <AuthScreen onAuthenticated={user => { setAccount(user); setActiveNav('Overview') }} />
  const loadWeather = async (latitude: number, longitude: number, selectedPlace: Place) => {
    setWeatherLoading(true); setWeatherError('')
    try {
      const params = new URLSearchParams({ latitude: String(latitude), longitude: String(longitude), current: 'temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code', daily: 'temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,weather_code', forecast_days: '5', timezone: 'auto' })
      const response = await fetch(`https://api.open-meteo.com/v1/forecast?${params}`)
      if (!response.ok) throw new Error('Weather service is unavailable right now. Please try again.')
      const data = await response.json() as Weather
      setWeather(data); setPlace(selectedPlace); setLocationOpen(false); setPlaceMatches([])
    } catch (error) {
      setWeatherError(error instanceof Error ? error.message : 'Could not load the forecast. Please try again.')
    } finally { setWeatherLoading(false) }
  }
  const searchPlace = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (locationQuery.trim().length < 2) { setWeatherError('Enter at least two letters for a town or city.'); return }
    setWeatherLoading(true); setWeatherError(''); setPlaceMatches([])
    try {
      const params = new URLSearchParams({ name: locationQuery.trim(), count: '5', language: 'en', format: 'json' })
      const response = await fetch(`https://geocoding-api.open-meteo.com/v1/search?${params}`)
      if (!response.ok) throw new Error('Location search is unavailable right now. Please try again.')
      const data = await response.json() as { results?: Place[] }
      if (!data.results?.length) throw new Error('No matching locations found. Try adding your state or country.')
      if (data.results.length === 1) await loadWeather(data.results[0].latitude, data.results[0].longitude, data.results[0])
      else { setPlaceMatches(data.results); setWeatherLoading(false) }
    } catch (error) {
      setWeatherError(error instanceof Error ? error.message : 'Could not search for that location.')
      setWeatherLoading(false)
    }
  }
  const useDeviceLocation = () => {
    setWeatherError('')
    if (!navigator.geolocation) { setWeatherError('This browser does not support location access. Search for your town instead.'); return }
    setWeatherLoading(true)
    navigator.geolocation.getCurrentPosition(
      position => loadWeather(position.coords.latitude, position.coords.longitude, { name: 'Current location', latitude: position.coords.latitude, longitude: position.coords.longitude }),
      () => { setWeatherLoading(false); setWeatherError('Location access was unavailable. Allow it in your browser, or search for your town instead.') },
      { enableHighAccuracy: false, timeout: 10000, maximumAge: 300000 },
    )
  }

  return <div className="app-shell">
    <aside className="sidebar">
      <a className="brand" href="#home" onClick={() => setActiveNav('Overview')} aria-label="Leafline home">
        <span className="brand-icon"><img src="/leafline-mark.svg" alt=""/></span><span>leafline<span className="brand-dot">.</span></span>
      </a>
      <div className="workspace-label">WORKSPACE</div>
      <nav className="main-nav" aria-label="Main navigation">
        {navItems.map(item => <button key={item.label} className={`nav-item ${activeNav === item.label ? 'selected' : ''}`} onClick={() => { setActiveNav(item.label); if (item.label === 'Plant scan') document.getElementById('scan-card')?.scrollIntoView({ behavior: 'smooth' }) }}><Icon name={item.icon}/><span>{item.label}</span>{item.label === 'Plant scan' && <span className="nav-new">NEW</span>}</button>)}
      </nav>
      <div className="sidebar-bottom">
        <button className="season-card" onClick={() => setActiveNav('Plant guide')}><span className="season-icon"><Icon name="sun" size={16}/></span><span className="season-copy"><strong>Growing season</strong><span>Plan for healthier crops</span></span><Icon name="chevron" size={15}/></button>
        <button className={`nav-item ${activeNav === 'Settings' ? 'selected' : ''}`} onClick={() => setActiveNav('Settings')}><Icon name="settings"/><span>Settings</span></button>
        <button className={`nav-item ${activeNav === 'Help & support' ? 'selected' : ''}`} onClick={() => setActiveNav('Help & support')}><Icon name="help"/><span>Help &amp; support</span></button>
        <div className="profile"><button className="profile-link" onClick={() => setActiveNav('Settings')}><span className="avatar">{account.full_name.split(/\s+/).map(part => part[0]).slice(0, 2).join('').toUpperCase()}</span><span className="profile-copy"><strong>{account.full_name}</strong><span>{account.email}</span></span></button><button className="signout-shortcut" onClick={signOut} aria-label="Sign out" title="Sign out">Exit</button></div>
      </div>
    </aside>

    <main className="main-area">
      <header className="topbar"><div className="breadcrumb">Workspace <span>/</span> <strong>{activeNav}</strong></div><div className="top-actions"><span className="today">{today}</span><div className="location-control" ref={locationControlRef}><button className="weather-pill" onClick={() => { setLocationOpen(!locationOpen); setWeatherError('') }} aria-expanded={locationOpen}><span className="weather-sun"><Icon name="sun" size={17}/></span><span><b>{weather ? `${Math.round(weather.current.temperature_2m)}°` : 'Weather'}</b> <small>{weather ? weatherDescription(weather.current.weather_code) : 'Set location'}</small></span><span className="weather-divider"/><span className="weather-place">{place?.name || 'Add location'}</span></button>{locationOpen && <div className="location-popover"><div className="popover-title">Local weather <button onClick={() => setLocationOpen(false)} aria-label="Close location panel"><Icon name="close" size={16}/></button></div><p>Choose a place to load its current conditions and 5-day forecast.</p><form onSubmit={searchPlace}><input value={locationQuery} onChange={e => setLocationQuery(e.target.value)} placeholder="Town, city or postal code" aria-label="Search location"/><button className="search-place" type="submit" disabled={weatherLoading}>{weatherLoading ? 'Loading…' : 'Search'}</button></form><button className="use-location" onClick={useDeviceLocation} disabled={weatherLoading}><Icon name="scan" size={15}/> Use my device location</button>{placeMatches.length > 0 && <div className="place-matches">{placeMatches.map((match, index) => <button key={`${match.latitude}-${match.longitude}-${index}`} onClick={() => loadWeather(match.latitude, match.longitude, match)}><strong>{match.name}</strong><span>{[match.admin1, match.country].filter(Boolean).join(', ')}</span><Icon name="chevron" size={14}/></button>)}</div>}{weatherError && <div className="weather-error">{weatherError}</div>}<small>Location is requested only when you choose this option.</small></div>}</div><div className="notification-wrap"><button className="icon-button notification" aria-label="Notifications" aria-expanded={notificationsOpen} onClick={() => setNotificationsOpen(!notificationsOpen)}><Icon name="bell" size={19}/><i/></button>{notificationsOpen && <div className="notification-popover"><strong>Notifications</strong><p>No new alerts yet. Your plant scan results and reminders will appear here.</p></div>}</div><button className="top-avatar avatar-button" onClick={() => setActiveNav('Settings')} aria-label="Open profile settings">{account.full_name.split(/\s+/).map(part => part[0]).slice(0, 2).join('').toUpperCase()}</button></div></header>
      <div className={`content-wrap ${activeNav === 'Plant scan' ? 'scan-view' : ''} ${!['Overview', 'Plant scan'].includes(activeNav) ? 'page-view-mode' : ''}`}>
        <section className="welcome-row"><div><div className="eyebrow"><span className="eyebrow-line"/> YOUR FIELD COMPANION</div><h1>Good morning, {account.full_name.split(/\s+/)[0]} <span className="wave">✳</span></h1><p className="welcome-sub">A little attention today can mean a healthier harvest tomorrow.</p></div></section>

        {activeNav === 'My plants' && <section className="nav-page"><div className="nav-page-heading"><div><div className="eyebrow"><span className="eyebrow-line"/> YOUR GROWING SPACE</div><h2>My plants</h2><p>Keep a simple list of the crops you’re caring for.</p></div></div>{pageMessage && <div className="page-message">{pageMessage}</div>}<form className="plant-add-form" onSubmit={addPlant}><label>Plant or plot name<input value={plantName} onChange={event => setPlantName(event.target.value)} required minLength={1} maxLength={80} placeholder="e.g. North field"/></label><label>Crop<select value={plantCrop} onChange={event => setPlantCrop(event.target.value)}><option>Tomato</option><option>Wheat</option><option>Cotton</option><option>Rice</option><option>Maize</option><option>Potato</option><option>Other</option></select></label><button type="submit" className="primary-button"><Icon name="plus" size={15}/> Add plant</button></form>{plants.length ? <div className="plant-list">{plants.map(plant => <article className="plant-row" key={plant.id}><span className="plant-row-icon"><Icon name="leaf" size={18}/></span><span className="plant-row-copy"><strong>{plant.name}</strong><small>{plant.crop}</small></span><button className="remove-plant" onClick={() => removePlant(plant)} aria-label={`Remove ${plant.name}`}><Icon name="close" size={16}/></button></article>)}</div> : <div className="page-empty"><span className="page-empty-icon"><Icon name="leaf" size={24}/></span><h3>Your growing space starts here</h3><p>Add a crop above to keep your plant notes together. You can connect scans to a saved crop later.</p></div>}</section>}

        {activeNav === 'Farm advisor' && <FarmAdvisor initialCase={advisorHandoff} onInitialCaseSent={() => setAdvisorHandoff(null)} weather={{
          place: place?.name ?? '',
          temperature_c: weather?.current.temperature_2m,
          humidity_pct: weather?.current.relative_humidity_2m,
          wind_kmh: weather?.current.wind_speed_10m,
          forecast_days: weather?.daily.time.map((date, index) => ({
            time: date,
            temperature_2m_max: weather.daily.temperature_2m_max[index],
            temperature_2m_min: weather.daily.temperature_2m_min[index],
            precipitation_sum: weather.daily.precipitation_sum[index],
            precipitation_probability_max: weather.daily.precipitation_probability_max[index],
          })) ?? [],
        }}/>}

        {activeNav === 'Plant guide' && <section className="nav-page"><div className="nav-page-heading"><div><div className="eyebrow"><span className="eyebrow-line"/> FIELD NOTES</div><h2>Plant guide</h2><p>Simple checks to help you understand what your plants may need.</p></div></div><div className="guide-grid"><article className="guide-card"><span className="guide-number">01 · PHOTO CHECK</span><h3>Take a useful leaf photo</h3><p>Use daylight when possible. Keep the leaf in focus and include the whole leaf plus a close view of any spots.</p><ul><li>Choose a leaf showing the change</li><li>Avoid strong shadows and glare</li><li>Include more than one affected leaf if you can</li></ul></article><article className="guide-card"><span className="guide-number">02 · OBSERVE</span><h3>Notice how it is changing</h3><p>Write down when you first saw the change and whether it is spreading to nearby plants.</p><ul><li>Check both sides of a leaf</li><li>Look at new and older growth</li><li>Note recent rain, heat, or watering</li></ul></article><article className="guide-card guide-card-warm"><span className="guide-number">03 · TREAT CAREFULLY</span><h3>Confirm before treatment</h3><p>Leaf symptoms can have several causes. Ask a local agriculture worker before using a pesticide.</p><ul><li>Follow the product label and local rules</li><li>Use the stated protective equipment</li><li>Keep people and animals away as directed</li></ul></article></div><div className="guide-note"><Icon name="shield" size={17}/><span>This guide is general information and cannot confirm a diagnosis. Follow local agricultural advice for your crop.</span></div></section>}

        {activeNav === 'Settings' && <section className="nav-page"><div className="nav-page-heading"><div><div className="eyebrow"><span className="eyebrow-line"/> YOUR ACCOUNT</div><h2>Settings</h2><p>Manage the basic details on your Leafline account.</p></div></div>{pageMessage && <div className="page-message">{pageMessage}</div>}<form className="settings-form" onSubmit={saveProfile}><label>Display name<input value={profileName} onChange={event => setProfileName(event.target.value)} required minLength={2} maxLength={80}/></label><label>Email address<input value={account.email} disabled/><small>Email changes aren’t available yet.</small></label><button className="primary-button" type="submit">Save changes <Icon name="arrow" size={15}/></button></form><div className="settings-session"><div><strong>Signed in</strong><span>{account.email}</span></div><button className="signout-button" onClick={signOut}>Sign out</button></div></section>}

        {activeNav === 'Help & support' && <section className="nav-page"><div className="nav-page-heading"><div><div className="eyebrow"><span className="eyebrow-line"/> WE’RE HERE TO HELP</div><h2>Help &amp; support</h2><p>Quick answers for using your plant health companion.</p></div></div><div className="help-list"><article><span>01</span><div><h3>How do I take a plant photo?</h3><p>Choose Upload photo or Use camera. Keep the leaf close, well lit, and in focus. The model checks for 15 PlantVillage classes. Results can be wrong, so confirm symptoms before treatment.</p></div></article><article><span>02</span><div><h3>Why does the app ask for my location?</h3><p>Only when you choose device location. It uses coordinates to show local weather. You can search for a town instead.</p></div></article><article><span>03</span><div><h3>Can I use a treatment suggested by a scan?</h3><p>Confirm the plant problem with a local agriculture expert first. Always follow local product labels and safety instructions.</p></div></article></div><div className="support-card"><Icon name="help" size={18}/><div><strong>Need help with your account?</strong><span>Use Settings to update your display name, or sign out from there.</span></div><button onClick={() => setActiveNav('Settings')}>Open settings <Icon name="arrow" size={14}/></button></div></section>}

        <section className="scan-card" id="scan-card">
          <div className="scan-copy"><div className="scan-badge"><Icon name="spark" size={14}/> SMART PLANT CHECK</div><h2>Let’s check on<br/>your <em>plant.</em></h2><p>Take a close-up photo of a leaf. We’ll help you understand what might be happening and what to do next.</p><div className="scan-trust"><span className="trust-icon"><Icon name="shield" size={15}/></span> A helpful guide, grown for your farm</div></div>
          <div className={`upload-panel ${dragging ? 'dragging' : ''} ${image ? 'has-image' : ''}`} onDragOver={e => { e.preventDefault(); setDragging(true) }} onDragLeave={() => setDragging(false)} onDrop={onDrop}>
            {image ? <><div className="preview-wrap"><img src={image} alt="Selected plant leaf"/><button className="remove-image" onClick={scanAgain} aria-label="Remove image"><Icon name="close" size={16}/></button><div className="preview-label"><span className="preview-dot"/> Photo ready</div></div><div className="selected-file"><span className="file-thumb"><Icon name="leaf" size={17}/></span><span className="file-info"><strong>{fileName}</strong><small>Ready for a plant check</small></span><button className="change-link" onClick={() => fileRef.current?.click()}>Change</button></div><button className="analyze-button" onClick={analyzeImage} disabled={analyzing}><Icon name="spark" size={17}/>{analyzing ? 'Analyzing photo?' : diagnosis ? 'Analyze again' : 'Check this plant'}<Icon name="arrow" size={17}/></button></> : <><div className="upload-icon"><Icon name="upload" size={21}/></div><strong className="upload-title">Add a photo of your plant</strong><span className="upload-hint">Choose a clear photo of the affected leaf</span><div className="upload-actions"><button className="primary-button" onClick={() => fileRef.current?.click()}><Icon name="upload" size={16}/> Upload photo</button><button className="secondary-button" onClick={openCamera}><Icon name="camera" size={17}/> Use camera</button></div><span className="file-hint">JPG or PNG · Up to 10 MB</span><div className="drop-hint">or drop an image here</div></>}
            <input ref={fileRef} type="file" accept="image/jpeg,image/png" hidden onChange={onFileChange}/>
            <input ref={cameraFileRef} type="file" accept="image/jpeg,image/png" capture="environment" hidden onChange={onFileChange}/>
          </div>
          <div className="scan-decor decor-one"/><div className="scan-decor decor-two"/>
        </section>
        {notice && <div className="inline-notice"><Icon name="alert" size={16}/>{notice}</div>}

        {diagnosis && <section className={`result-card ${diagnosis.healthy ? 'is-healthy' : 'has-disease'}`}><div className="result-heading"><div><div className="result-kicker"><span className="demo-dot"/>{diagnosis.uncertain ? 'LOW MODEL SCORE - REVIEW NEEDED' : 'MODEL SUGGESTION'}</div><h2>{diagnosis.healthy ? `${diagnosis.crop} appears healthy` : diagnosis.condition}</h2><p>{diagnosis.crop} - Model result for this photo</p></div><div className="confidence"><span>MODEL SCORE</span><strong>{Math.round(diagnosis.score * 100)}%</strong></div></div><div className="result-body"><div className="result-image"><img src={image || ''} alt="Plant photo used for the scan; not sent to the farm adviser"/><span><Icon name="clock" size={13}/> Just now</span></div><div className="result-details"><div className="result-note"><span className="note-icon"><Icon name="alert" size={17}/></span><p>{diagnosis.disclaimer}</p></div>{diagnosis.top_predictions.length > 1 && <div className="top-predictions"><strong>Other model matches</strong><div>{diagnosis.top_predictions.slice(1).map(item => <span key={item.label}>{item.condition} - {Math.round(item.score * 100)}%</span>)}</div></div>}<h3>Precautions</h3><div className="steps">{diagnosis.precautions.map((precaution, index) => <div className="step" key={`${index}-${precaution}`}><span className="step-number">{String(index + 1).padStart(2, '0')}</span><p><span>{precaution}</span></p></div>)}</div><button className="text-action" onClick={askFarmAdvisorAboutScan}>Ask the farm adviser <Icon name="arrow" size={15}/></button></div></div></section>}

        <section className="section-heading"><div><div className="eyebrow"><span className="eyebrow-line"/> YOUR GROWING SPACE</div><h2>A better day for your plants</h2></div><button className="view-all" onClick={openMyPlants}>View all <Icon name="arrow" size={15}/></button></section>
        <section className="overview-grid"><article className="stat-card plants-card"><div className="card-top"><div className="stat-icon green"><Icon name="leaf" size={19}/></div><span className="card-label">MY PLANTS</span><button className="mini-menu" onClick={openMyPlants} aria-label="Open my plants">···</button></div><div className="stat-number">{plants.length.toString().padStart(2, '0')} <span>plants saved</span></div><div className="plant-chip-row">{plants.slice(0, 3).map(plant => <span className="plant-chip" key={plant.id}><i/>{plant.crop}</span>)}{plants.length === 0 && <span className="plants-empty-chip">No plants added yet</span>}{plants.length > 3 && <span className="plant-chip more">+{plants.length - 3}</span>}</div><div className="card-foot"><button className="card-link" onClick={openMyPlants}><span>Manage your growing space</span><Icon name="arrow" size={15}/></button></div></article>
          <article className="stat-card weather-card"><div className="card-top"><div className="stat-icon yellow"><Icon name="sun" size={19}/></div><span className="card-label">{weather ? 'LOCAL CONDITIONS' : 'WEATHER FORECAST'}</span><button className="refresh-weather" onClick={openLocationPicker}>{place ? 'Change' : 'Set location'}</button></div>{weather ? <><div className="condition-main"><strong>{weatherDescription(weather.current.weather_code)} in {place?.name}</strong><span>Current conditions · weather data by Open-Meteo</span></div><div className="weather-stats"><div><Icon name="sun" size={16}/><span><b>{Math.round(weather.current.temperature_2m)}°C</b><small>Temperature</small></span></div><div><Icon name="droplet" size={16}/><span><b>{weather.current.relative_humidity_2m}%</b><small>Humidity</small></span></div><div><Icon name="wind" size={16}/><span><b>{Math.round(weather.current.wind_speed_10m)} km/h</b><small>Wind</small></span></div></div></> : <><div className="condition-main"><strong>{weatherLoading ? 'Loading local forecast…' : 'See weather near your field'}</strong><span>Choose a town or share your device location</span></div><button className="weather-cta" onClick={openLocationPicker}>Add a location <Icon name="arrow" size={14}/></button></>}</article>
          <article className="forecast-card">{weather ? <><div className="forecast-head"><div><div className="tip-top"><span className="tip-sun"><Icon name="sun" size={16}/></span><span>5-DAY FORECAST</span></div><h3>{place?.name} outlook</h3></div><button onClick={openLocationPicker}>Change location</button></div><div className="forecast-days">{weather.daily.time.map((date, index) => <div className="forecast-day" key={date}><span>{dayLabel(date, index)}</span><strong>{weatherDescription(weather.daily.weather_code[index])}</strong><b>{Math.round(weather.daily.temperature_2m_max[index])}° <i>{Math.round(weather.daily.temperature_2m_min[index])}°</i></b><small><Icon name="droplet" size={12}/>{weather.daily.precipitation_probability_max[index]}% · {weather.daily.precipitation_sum[index]} mm</small></div>)}</div><div className="forecast-source">Forecast from <a href="https://open-meteo.com/" target="_blank" rel="noreferrer">Open-Meteo</a>. Weather helps with planning; it does not diagnose plant disease.</div></> : <><div className="forecast-head"><div><div className="tip-top"><span className="tip-sun"><Icon name="spark" size={16}/></span><span>PLANT HEALTH OUTLOOK</span></div><h3>Spot conditions to watch</h3></div></div><p className="risk-placeholder">Once your location and crop are selected, this area can combine local weather with crop-specific guidance. Weather by itself can’t confirm or predict a disease.</p><button className="weather-cta" onClick={openLocationPicker}>Set location to start <Icon name="arrow" size={14}/></button></>}</article></section>
        {fieldBriefing && <section className="field-advisory"><div className="field-advisory-head"><div><span className="advisor-eyebrow">FIELD WATCH · {place?.name}</span><h3>{briefingLoading ? 'Refreshing your field notes…' : fieldBriefing.answer}</h3></div><button onClick={() => setActiveNav('Farm advisor')}>Open Farm Advisor <Icon name="arrow" size={15}/></button></div><div className="field-advisory-actions">{fieldBriefing.actions.slice(0, 2).map((action, index) => <div key={index}><span>{String(index + 1).padStart(2, '0')}</span>{action}</div>)}</div><div className="field-advisory-source">Based on local forecast · Not a disease prediction · <a href={fieldBriefing.sources[0]?.url} target="_blank" rel="noreferrer">{fieldBriefing.sources[0]?.title ?? 'IMD crop advisory'} ↗</a></div></section>}
        {!weather && <section className="field-advisory field-advisory-empty"><div><span className="advisor-eyebrow">FIELD WATCH</span><h3>Connect your local forecast to get practical field reminders</h3><p>Weather helps with planning, while your crop and field observations guide the next step.</p></div><button onClick={openLocationPicker}>Add a location <Icon name="arrow" size={15}/></button></section>}
        <footer className="footer"><span>Made for the people who grow our food <span className="footer-heart">♥</span></span><span>Leafline <span className="footer-sep">·</span> Your field companion</span></footer>
      </div>
    </main>
    {cameraOpen && <div className="camera-backdrop" role="presentation" onMouseDown={event => { if (event.target === event.currentTarget) closeCamera() }}><section className="camera-dialog" role="dialog" aria-modal="true" aria-labelledby="camera-title"><div className="camera-dialog-head"><div><span className="camera-eyebrow">PLANT PHOTO</span><h2 id="camera-title">Frame a leaf</h2></div><button className="camera-close" onClick={closeCamera} aria-label="Close camera"><Icon name="close" size={19}/></button></div><div className="camera-view"><video ref={videoRef} autoPlay playsInline muted/><div className="camera-guide"/><span className="camera-tip">Move close and keep the leaf in focus</span></div><div className="camera-dialog-actions"><button className="camera-cancel" onClick={closeCamera}>Cancel</button><button className="camera-capture" onClick={capturePhoto}><span/><b>Take photo</b></button></div><p className="camera-privacy">When you analyze it, the photo is sent to Leafline's backend and is not stored by this endpoint.</p></section></div>}
  </div>
}

export default App
