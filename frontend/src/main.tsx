import React from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'
import './styles.css'
import './weather.css'
import './pages.css'
import './advisor.css'

createRoot(document.getElementById('root')!).render(
  <React.StrictMode><App /></React.StrictMode>,
)
