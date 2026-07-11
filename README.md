# AI Attendance

AI-powered classroom attendance system using face recognition and voice biometrics, backed by Supabase.

This repository contains two subprojects:

- **`ai-attendance-project-app`** — the main Streamlit application (attendance capture, enrollment, dashboards).
- **`ai-attendance-project-landing`** — a Flask landing page.

## Getting started

### App (Streamlit)

```bash
cd ai-attendance-project-app
pip install -r requirements.txt
# Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml and add your Supabase credentials.
streamlit run app.py
```

### Landing page (Flask)

```bash
cd ai-attendance-project-landing
pip install -r requirements.txt
python app.py
```
