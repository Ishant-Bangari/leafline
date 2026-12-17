# Leafline API

The FastAPI backend handles account sessions, saved plants and farm profiles, plant-photo inference, and adviser requests. It uses SQLAlchemy for database access and TensorFlow/Keras for image inference.

## Local setup (PowerShell)

Run these commands from the project root. The repository's `.venv-training` environment is used here because it includes TensorFlow.

```powershell
.\.venv-training\Scripts\python.exe -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```

Set `SECRET_KEY` in `backend\.env` to a private random value. For example:

```powershell
.\.venv-training\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

Keep `.env` files and provider keys private. `backend/.env.example` lists the supported settings. In development, the app can generate a temporary signing key if `SECRET_KEY` is empty; production requires an explicitly configured key.

Start the API from the project root:

```powershell
Push-Location backend
..\.venv-training\Scripts\python.exe -m uvicorn main:app --reload
Pop-Location
```

The API listens at `http://127.0.0.1:8000`. FastAPI's interactive API page is available at `http://127.0.0.1:8000/docs` while the server is running. Start the frontend separately; Vite proxies `/api` requests to this server.

## Adviser providers

`ADVISOR_PROVIDER` selects the chat implementation:

- `gemini` (default): uses Google's `google-genai` SDK and `GEMINI_API_KEY` when a key is configured. `GEMINI_MODEL` selects the model; the example defaults to `gemini-flash-latest`. With no key, it uses the built-in rules-based provider.
- `huggingface`: uses the Hugging Face chat-completions endpoint and `HF_TOKEN`. `HF_CHAT_MODEL` and `HF_CHAT_URL` can be configured. With no token, it uses the rules-based provider.
- Any other value, including `rules`, selects rules-based replies directly.

Gemini and Hugging Face are external services. When selected and configured, the backend sends the question and relevant text context to that provider. Use provider accounts and data according to their current terms. Never put provider credentials in frontend code.

The adviser may receive the farm profile, selected crop, weather details, up to six recent conversation turns, and (when asking about a scan) a structured text summary of the model result. It does not receive the uploaded image. Chat turns are held in browser memory and sent as context; the app does not persist chat history in SQLite. The adviser links to official agricultural pages, but does not fetch their contents for a response.

## Image diagnosis

`POST /api/diagnose` requires a signed-in user and accepts one JPG or PNG image up to 10 MB. The endpoint validates the upload, passes its bytes to `backend/inference.py`, and returns the top three class matches, score, precautions, and uncertainty information. It does not save the photo.

By default, inference loads `training/results/best_plant_disease_model.keras` and the matching `training/results/labels.json`. The model is loaded lazily and cached in the backend process, so its first diagnosis request can take longer. To load a deployment copy instead, set `PLANT_MODEL_DIR` to a directory containing those two expected filenames. See [training documentation](../training/README.md) for the training artifacts and their limits.

## Database and sessions

`DATABASE_URL` defaults to `sqlite:///./plantcare.db`. When launched using the commands above, the database is in `backend/plantcare.db`. SQLAlchemy also supports other configured database URLs, including MySQL through the installed PyMySQL driver. Changing the URL does not migrate or copy existing SQLite data.

The backend creates tables from its SQLAlchemy models at startup. This is convenient for a local project; schema changes for a deployed database should use a migration process. Users, plant records, and farm profiles are stored. Uploaded scan photos and chat histories are not.

Passwords are hashed with Argon2. A signed session token is set in an HTTP-only cookie. CORS origins and cookie security are configurable through `FRONTEND_ORIGINS` and `COOKIE_SECURE`; match them to the deployed frontend and HTTPS setup before deployment.

## API routes

| Method | Route | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Basic API health response |
| `POST` | `/api/auth/register` | Create account and start a session |
| `POST` | `/api/auth/login` | Verify credentials and start a session |
| `GET` | `/api/auth/me` | Return the signed-in account |
| `POST` | `/api/auth/logout` | Clear the session cookie |
| `PATCH` | `/api/auth/profile` | Update the account display name |
| `GET`, `POST` | `/api/plants` | List or add the signed-in user's plants |
| `DELETE` | `/api/plants/{plant_id}` | Remove one of the user's plants |
| `GET`, `PUT` | `/api/advisor/profile` | Load or save farm context |
| `GET` | `/api/advisor/briefing` | Return a weather-based checklist |
| `POST` | `/api/advisor/chat` | Get a rules-based or hosted chat reply |
| `POST` | `/api/diagnose` | Classify an uploaded plant photo |

Most application routes require the session cookie. Request and response schemas are defined in `main.py` with Pydantic.
