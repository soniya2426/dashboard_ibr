# Luxury Skincare Multi‑Brand Dashboard (No scikit‑learn)

This version avoids scikit‑learn so it builds cleanly on Python 3.13 in Streamlit Cloud, while still providing 15+ visuals.

## Run locally
```bash
pip install -r requirements.txt
streamlit run streamlit_app_presentation_nosk.py
```

## Deploy (Streamlit Cloud)
1. Push to GitHub (ensure `ibr final responses for dashboard 2.xlsx` is at repo root).
2. In Streamlit Cloud → New app → select repo/branch.
3. Main file path: `streamlit_app_presentation_nosk.py`.