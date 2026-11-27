# Leafline API

FastAPI backend for account, plant-list, and plant-photo diagnosis features. The diagnosis route loads the trained 15-class model from `training/results` on its first request.

## Run locally (PowerShell)

From the project root, use the Python 3.13 environment that has TensorFlow installed:

```powershell
.\.venv-training\Scripts\python.exe -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```

Replace `SECRET_KEY` in `.env` with a random value from:

```powershell
.\.venv-training\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

Generative chat uses Google's `google-genai` Python SDK by default. Create an API key in [Google AI Studio](https://aistudio.google.com/apikey), put it in `GEMINI_API_KEY` in `backend\.env`, and keep it out of the frontend and chat. The default model is `gemini-flash-latest`; the backend uses the `v1beta` API because this alias is available there. The backend creates a chat for each request and sends up to six recent turns from the browser as context; it does not save chat history in the app database. Free-tier limits and data terms apply, so avoid real farmer or personal data while testing. With no Gemini key, the app uses limited rules-based replies. Set `ADVISOR_PROVIDER=huggingface` to use the optional Hugging Face adapter instead.

The adviser sends the current question, farm profile, available forecast, and up to six previous exchanges held in the browser session. It does not save chat history to the database. It links to official reference pages but does not fetch their contents yet, so the model is instructed not to claim that a link supports a specific statement.

Then start the API:

```powershell
Push-Location backend
..\.venv-training\Scripts\python.exe -m uvicorn main:app --reload
Pop-Location
```

It listens on `http://127.0.0.1:8000`. Start the frontend separately with `npm run dev` from `frontend`. Vite forwards local `/api` requests to this service. SQLite creates `plantcare.db` in the backend working folder. The first diagnosis request loads TensorFlow and the model, so it can take longer than later requests.

## Database

`DATABASE_URL` defaults to SQLite locally. SQLAlchemy also supports a MySQL URL such as `mysql+pymysql://user:password@host/database`; configure it through the environment for a hosted deployment. Changing the URL does not move existing SQLite data automatically.

## Auth endpoints

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/auth/logout`
- `PATCH /api/auth/profile`
- `GET /api/plants`, `POST /api/plants`, `DELETE /api/plants/{plant_id}`
- `POST /api/diagnose` — authenticated JPG/PNG upload, maximum 10 MB

Passwords are hashed with Argon2. The browser session is an HTTP-only cookie. Before opening account creation to the public, add rate limiting, email verification, password recovery, database migrations, backups, and deployment-specific cookie/CORS settings.

The model can be deployed in a separate mounted folder by setting `PLANT_MODEL_DIR` to the folder containing `best_plant_disease_model.keras` and `labels.json`. Keep those two files together. The endpoint does not save uploaded photos or suggest chemical treatments.
