export type Account = { id: number; full_name: string; email: string }
export type PlantRecord = { id: number; name: string; crop: string }
export type PredictionClass = { label: string; condition: string; score: number }
export type DiagnosisResult = {
  crop: string
  condition: string
  label: string
  score: number
  healthy: boolean
  uncertain: boolean
  top_predictions: PredictionClass[]
  precautions: string[]
  disclaimer: string
}
export type DiagnosisChatHandoff = {
  id: number
  diagnosis: DiagnosisResult
}
export type AdvisorDiagnosisContext = Pick<DiagnosisResult, 'crop' | 'condition' | 'label' | 'score' | 'healthy' | 'uncertain' | 'top_predictions' | 'precautions' | 'disclaimer'>
export type FarmProfile = {
  state: string
  district: string
  crops: string[]
  language: 'en' | 'hi'
  soil_type: string
  irrigation: string
}
export type AdvisorWeather = {
  place: string
  temperature_c?: number
  humidity_pct?: number
  wind_kmh?: number
  forecast_days: { time?: string; temperature_2m_max?: number; temperature_2m_min?: number; precipitation_sum?: number; precipitation_probability_max: number }[]
}
export type AdvisorReply = {
  answer: string
  actions: string[]
  sources: { title: string; url: string; publisher: string }[]
  mode: string
}

const API_BASE = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '')

export async function apiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers)
  const isFormData = typeof FormData !== 'undefined' && init.body instanceof FormData
  if (init.body && !isFormData && !headers.has('Content-Type')) headers.set('Content-Type', 'application/json')
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    credentials: 'include',
    headers,
  })
  if (!response.ok) {
    const body = await response.json().catch(() => ({})) as { detail?: string | { msg?: string }[] }
    const detail = Array.isArray(body.detail) ? body.detail.map(item => item.msg).filter(Boolean).join(' ') : body.detail
    throw new Error(detail || `Request failed (${response.status}).`)
  }
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}
