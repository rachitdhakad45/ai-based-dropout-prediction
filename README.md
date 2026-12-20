# Dropout AI

React and FastAPI student support prototype with XGBoost predictions, SHAP explanations, instant student registration and PostgreSQL or SQLite assessment history.

## [Launch the live demo](https://dropout-ai-rachit.onrender.com/)

The free server sleeps when idle. Allow about a minute for the first visit after inactivity.

Open the app and choose either demo directly on the welcome screen. No registration or password is required.

- **Explore Admin Demo** opens a dashboard with 25 fictional students and 12 model-generated assessments. Try adding a student, saving a prediction and exploring SHAP contributions.
- **Explore Student Demo** opens a sample profile with a saved assessment and counselling recommendations.

Each launch creates an independent in-memory database. Use fictional data only. Exit demo to discard your changes, or let the session expire after 30 minutes. Demo chat allows up to three Groq replies per session when configured, then falls back to offline guidance. Real student accounts and administrative credentials stay separate.

## Run locally

Use Node 24+ and Python 3.13 in a virtual environment. From the repository root run

```sh
cd frontend
npm ci
npm run lint
npm run build
cd ../backend
python -m pip install -r runtime.txt
python -m unittest test_portal
```

Copy backend/.env.example to backend/.env. Set JWT_SECRET_KEY to a random secret generated with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Set DEFAULT_ADMIN_EMAIL and a unique DEFAULT_ADMIN_PASSWORD of at least 12 characters for first startup. Existing accounts retain their passwords. Alternatively run `python create_admin.py`.

From backend run `python -m uvicorn api.main:app --port 8000` and open http://127.0.0.1:8000. For frontend development run `npm run dev` in frontend alongside the API.

Register a synthetic student and sign in immediately with the same email and password. An admin can select the student in Student Prediction. Sign in as the student to review saved results. Chat provides labelled rule-based guidance without a working GROQ_API_KEY. If configured, messages are sent to Groq. Avoid entering personal information.

## Container deployment

Build the root Dockerfile. Configure the same secrets through the host. For Neon, set DATABASE_URL to a private TLS-enabled PostgreSQL connection string. The Render blueprint requests this value and generates JWT_SECRET_KEY. Without DATABASE_URL, mount a persistent volume at /data and set DATABASE_PATH=/data/dropout.db for SQLite. Existing local records are not transferred. Use one replica and one Uvicorn worker. Restarting the process clears demo sessions. The service reads PORT and exposes /health. Keep secrets and database backups private.

## Model limitations

The form uses sample defaults for hidden features. The dashboard reports saved test accuracy, not accuracy on registered students. Use synthetic data for demos and avoid using predictions for eligibility decisions. The separate counselling page shows illustrative examples. Training and analysis scripts use backend/requirements.txt.

Data adapted from [Predict Students' Dropout and Academic Success](https://doi.org/10.24432/C5MC89), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The processed dataset selects early-warning features.
