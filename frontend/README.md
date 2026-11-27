# Leafline frontend

React + TypeScript frontend for the plant health project. The scan screen currently uses a clearly labeled demo result; it does not call a model or provide a real diagnosis.

## Start the frontend

From this folder, install dependencies with `npm install`, then run `npm run dev`. Vite will print the local address to open in a browser.

The upload and camera controls create a local image preview. The weather panel uses Open-Meteo's geocoding and forecast APIs directly from the browser; the visitor can search a place or choose to share device location. Device location is only requested after that button is pressed. Open-Meteo asks for attribution and its free tier is for non-commercial use, so check its current terms before a public/commercial launch.

The app expects the FastAPI backend to be running at `http://127.0.0.1:8000`; Vite proxies `/api` requests there during local development. Account creation/sign-in, profile name changes, and plant lists use the backend and its SQLite database. See the backend README for startup steps.

The plant diagnosis remains a demo. Weather is useful context, but crop-specific disease risk needs validated crop/pathogen rules or a separate model before the app should present disease forecasts. The later model integration can replace the demo action in `src/App.tsx` with an API request and real prediction data.
