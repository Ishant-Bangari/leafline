# Leafline frontend

The frontend is a React 18 and TypeScript app built with Vite. It handles account screens, the saved plant list, photo capture and upload, weather lookup, and the farm-adviser conversation. The backend README describes the API and how to run both services.

## Start the frontend

From this folder:

```powershell
npm install
npm run dev
```

Vite prints the local browser address. The backend must also be running for account, saved-data, scan, and adviser features. In development, `vite.config.ts` forwards `/api` requests to `http://127.0.0.1:8000`.

To create a production frontend bundle:

```powershell
npm run build
```

## Data flow

- `src/api.ts` defines the app's request helper and TypeScript API data types. It includes browser credentials so the backend's HTTP-only session cookie is sent with API requests.
- Sign-in, account profile changes, plant lists, and farm profiles use the FastAPI backend.
- Plant photos are sent to `POST /api/diagnose`. The result shown by the app comes from the backend's configured trained model; it is not a canned demo diagnosis. The browser checks JPG/PNG type and 10 MB maximum before upload.
- The farm adviser sends the question, farm/weather context, recent turns, and—when relevant—the structured scan result to `POST /api/advisor/chat`. The image itself is not sent to the chat provider.
- Conversation turns remain in browser memory for the current app session; they are not saved as chat history by the backend.

Empty-state text, explanatory guide content, and the no-alerts message are static interface copy. They are not fake plant records or generated scan predictions.

## Weather and location

The browser calls Open-Meteo's geocoding and forecast APIs directly. A visitor can search for a place or choose the device-location option. The browser requests device location only after that option is selected. Weather values are used for the forecast and adviser context; they do not confirm or predict a plant disease.

## Configuration

The frontend uses relative `/api` paths in development. `VITE_API_URL` can set a different API base URL at build time. For a deployed app, configure it together with the backend's `FRONTEND_ORIGINS` and cookie security. Do not place Gemini or Hugging Face credentials in frontend variables or source files; provider calls belong to the backend.
