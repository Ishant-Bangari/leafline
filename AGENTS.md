# Repository Guidelines

## Project Structure & Module Organization

- `frontend/src/` contains the React and TypeScript UI; `api.ts` centralizes API requests and types, while components and page styles live alongside the app entry points.
- `backend/` contains the FastAPI application (`main.py`), model inference (`inference.py`), configuration examples, and Python dependencies. The SQLite database is created locally here.
- `training/` holds training code, the comparison notebook, labels, metrics, and model artifacts. Training datasets are external and are not checked in.
- `output/` stores generated project deliverables. Avoid committing temporary files, local databases, secrets, or regenerated model artifacts unless a change specifically requires them.

## Build, Test, and Development Commands

- `cd frontend; npm install` installs frontend dependencies; `npm run dev` starts the Vite development server.
- `npm run build` runs TypeScript project checks and creates the production bundle in `frontend/dist/`; `npm run preview` serves that bundle locally.
- From the project root, start the API with `..\.venv-training\Scripts\python.exe -m uvicorn main:app --reload` after changing into `backend/`. Install backend dependencies with `python -m pip install -r backend/requirements.txt` in an environment with TensorFlow available.
- Train a model with `python training/train_local.py --dataset "<path-to-PlantVillage>"`; training is optional for UI/API changes.

## Coding Style & Naming Conventions

Use the existing TypeScript style: two-space indentation, semicolons, `PascalCase` for React components, and `camelCase` for values and functions. Keep API types and request behavior in `frontend/src/api.ts`. In Python, use four spaces, `snake_case` for functions and variables, and follow the surrounding FastAPI/Pydantic patterns. No formatter or linter is configured; keep changes consistent with adjacent code.

## Testing Guidelines

No dedicated automated test framework or coverage target is configured. For frontend changes, run `npm run build`. For backend changes, start the API and exercise affected routes through `/docs` or the app. Verify both services for changes that cross the API boundary.

## Commit & Pull Request Guidelines

Recent commits use short, plain summaries (for example, `text fix`). Keep commit subjects concise and describe the user-visible change. Pull requests should explain the change and setup or configuration impact, link related issues when available, and include screenshots for UI changes. Note any model or dataset assumptions when changing inference or training behavior.

## Security & Configuration

Keep `backend/.env` and provider credentials private; use `.env.example` to document configuration. Never put service keys in frontend code. Treat model predictions as guidance rather than confirmed diagnosis.
