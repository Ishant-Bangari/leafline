# Leafline Plant Care

Leafline is a plant-care web app with a React and TypeScript frontend, a FastAPI backend, a SQLite database, a trained plant-image classifier, weather data, and an optional chat-based farm adviser.

## What the app does

- Creates accounts and keeps each account's plant list and farm profile in the backend database.
- Accepts JPG or PNG leaf photos and sends them to the backend's trained TensorFlow model for classification.
- Shows the model's top matches, score, general precautions, and uncertainty note. The photo is processed for the request and is not saved by the diagnosis endpoint.
- Loads location search and forecast data from Open-Meteo. Device location is requested only after the user chooses that option.
- Sends questions and text context to Gemini when configured, to Hugging Face when selected, or to the built-in rules-based adviser when the selected provider has no key.

There is no seeded example diagnosis: a scan result comes from the submitted photo and the configured model. Empty-state messages and the plant guide are static interface content; they are not scan results or stored user data.

## Request flow

```text
Browser (React + TypeScript)
  ├─ account, plants, farm profile, chat, and photo requests → /api → FastAPI
  │                                                           ├─ SQLite via SQLAlchemy
  │                                                           ├─ TensorFlow image inference
  │                                                           └─ Gemini / Hugging Face / rules-based adviser
  └─ location search and forecast requests → Open-Meteo
```

During local development, Vite proxies frontend `/api` requests to `http://127.0.0.1:8000`. The app and backend run as separate processes.

## Technology

- Frontend: React 18, TypeScript, Vite
- Backend: Python, FastAPI, Pydantic, SQLAlchemy
- Database: SQLite by default; a MySQL connection URL can be configured
- Account security: Argon2 password hashing and a signed session token in an HTTP-only cookie
- Image model: TensorFlow/Keras MobileNetV2 by default, trained for 15 PlantVillage classes
- Adviser: Gemini by default, optional Hugging Face provider, and a rules-based fallback
- Weather: Open-Meteo geocoding and forecast APIs, called by the browser

## Project folders

- `frontend/` — React application and Vite configuration
- `backend/` — API routes, database models, authentication, adviser providers, and image inference
- `training/` — training script, comparison notebook, model files, class labels, and evaluation metrics
- `output/` — project report artifact

## Run locally

Follow [backend setup](backend/README.md) and [frontend setup](frontend/README.md). The backend must be running for sign-in, saved plant data, scans, and adviser requests. Weather requests go directly from the browser to Open-Meteo.

## Model scope

The default backend model recognizes 15 classes for tomato, potato, and bell pepper. Its saved test metrics are measured on held-out PlantVillage images, not independent farm photos. Treat predictions as an initial clue, not a confirmed diagnosis or treatment prescription. See [training details](training/README.md).
