# Dropout AI

**An early warning and counselling portal for student support teams.** Advisors can use admission and first-semester data to estimate student outcomes, inspect the factors behind a prediction and recommend support. Students can review their assessments and ask for study guidance.

[**Launch the live demo**](https://dropout-ai-rachit.onrender.com/) &nbsp; | &nbsp; [Screenshots](#screenshots) &nbsp; | &nbsp; [Model results](#model-results) &nbsp; | &nbsp; [Run locally](#run-locally)

**No sign-in required for either demo.** The free server may take about a minute to wake up after inactivity.

## Try it in two minutes

1. **Explore Admin Demo** opens a dashboard with 25 fictional students and 12 assessments. Select **Start Prediction**, choose a student, review the inputs and click **Predict Dropout Risk**. Compare the probabilities for Dropout, Enrolled and Graduate.
2. **Explainability** shows how individual features influence the model's dropout score for a sample record. Switch between samples to see how the contributions change.
3. **Exit demo**, then choose **Explore Student Demo**. Expand **My assessments** to see a saved prediction and suggested support. In **AI Counsellor**, try asking for a 45-minute algebra revision plan.

Each demo starts with its own sample database. Admin demo edits stay in that session. The student demo opens a separate example. Changes expire on exit or after 30 minutes.

## Screenshots

| Admin dashboard | SHAP explanation | Student assessment |
| :---: | :---: | :---: |
| [![Dashboard showing student counts and test accuracy](docs/screenshots/admin.jpg)](docs/screenshots/admin.jpg) | [![Feature contributions that raise or lower the dropout score](docs/screenshots/explanation.jpg)](docs/screenshots/explanation.jpg) | [![Assessment with tutoring and faculty counselling recommendations](docs/screenshots/student.jpg)](docs/screenshots/student.jpg) |
| Review the latest prediction per student | Inspect a sample prediction | Read suggested next steps |

## Features

- **Student records** &mdash; Students can register and sign in immediately. Admins can add records and search by name or roll number.
- **Risk assessment** &mdash; A single submission saves the predicted outcome, class probabilities and rule-based recommendations to the selected student's history.
- **Explainability** &mdash; Tree SHAP ranks the ten largest feature contributions for a sample. These describe model behaviour and do not establish causation.
- **AI counselling** &mdash; Groq answers academic support questions in English or Hinglish. Demo sessions allow up to three AI replies, subject to shared limits. Labelled offline guidance remains available when AI is unavailable.

## Model results

The deployed **XGBoost** model correctly classified **647 of 885 held-out records (73.11%)** across three outcomes. Of the 284 students who dropped out, it identified 202. That gives **71.13% dropout recall** and **77.69% dropout precision** (202 of 260 flagged records).

| Model | Accuracy | Macro F1 | Weighted F1 |
| :--- | ---: | ---: | ---: |
| XGBoost (deployed) | **73.11%** | 0.647 | 0.720 |
| Random Forest | 72.77% | **0.673** | **0.730** |
| Logistic Regression | 69.94% | 0.659 | 0.712 |

XGBoost had the highest overall accuracy. Random Forest scored higher on both F1 measures. The hardest class for XGBoost was **Enrolled**, with 51 of 159 cases correctly classified.

**Evaluation.** The [UCI student dataset](https://doi.org/10.24432/C5MC89) contains 4,424 records. A stratified split with seed 42 assigned 3,539 to training and 885 to testing. Preprocessing transformed 30 input fields into 231 features using scaling and one-hot encoding.

[Preprocessing](backend/ml/preprocessing.py) &middot; [Training](backend/ml/train_models.py) &middot; [Saved metrics](backend/artifacts/models/model_comparison.json) &middot; [XGBoost confusion matrix](backend/artifacts/evaluation/xgboost_confusion_matrix.png)

> **Scope and privacy**
> This portfolio prototype uses sample defaults for fields the form omits. The scores above describe the held-out dataset. Use predictions to start a support conversation and avoid using them for eligibility decisions. Use fictional data only. Chat questions may be sent to Groq.

## Tech stack

| Layer | Implementation |
| --- | --- |
| Interface | React, Vite, Tailwind CSS, Axios |
| API and authentication | Python, FastAPI, JWT, Argon2 password hashing |
| Machine learning | pandas, NumPy, scikit-learn, XGBoost, SHAP |
| Counselling | Rule-based recommendations and Groq Cloud (`openai/gpt-oss-20b`) |
| Data | Neon PostgreSQL for hosted records, SQLite for local use and isolated demos |
| Deployment | [Docker](Dockerfile) and [Render](render.yaml) serving the built frontend and API together |

## Run locally

<details>
<summary>Installation, configuration and tests</summary>

Use Python 3.13 in a virtual environment and Node.js 24 or later. From the repository root run

```sh
cd frontend
npm ci
npm run lint
npm run build
cd ../backend
python -m pip install -r runtime.txt
python -m unittest test_portal
```

Copy [backend/.env.example](backend/.env.example) to `backend/.env`. Keep this file private.

| Variable | Purpose |
| --- | --- |
| `JWT_SECRET_KEY` | Required. Generate a secret with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. |
| `DEFAULT_ADMIN_EMAIL`, `DEFAULT_ADMIN_PASSWORD` | Optional first-run admin setup. Use a unique password of at least 12 characters. Existing passwords are preserved. |
| `GROQ_API_KEY` | Optional. Enables AI chat when quota is available. |
| `DATABASE_URL` | Optional PostgreSQL connection string. Defaults to local SQLite when unset. |

From `backend`, run `python -m uvicorn api.main:app --port 8000` and open [localhost](http://127.0.0.1:8000). To create an admin manually, run `python create_admin.py`. For frontend development, run `npm run dev` in `frontend` alongside the API.

The [integration test](backend/test_portal.py) covers registration, role restrictions, prediction history, demo isolation and chat fallback. Training and analysis scripts use [requirements.txt](backend/requirements.txt).

</details>

<details>
<summary>Container deployment</summary>

Build the root Dockerfile. Configure the same secrets through the host. For Neon, set DATABASE_URL to a private TLS-enabled PostgreSQL connection string. The Render blueprint requests this value and generates JWT_SECRET_KEY. Without DATABASE_URL, mount a persistent volume at /data and set DATABASE_PATH=/data/dropout.db for SQLite. Existing local records are not transferred. Use one replica and one Uvicorn worker. Restarting the process clears demo sessions. The service reads PORT and exposes /health. Keep secrets and database backups private.

</details>

## Dataset credit

Data adapted from [Predict Students' Dropout and Academic Success](https://doi.org/10.24432/C5MC89), UCI Machine Learning Repository, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The processed dataset selects early-warning features.
