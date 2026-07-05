# QuantLab Deployment Guide

This guide prepares QuantLab for deployment as a public portfolio project.

## Recommended Option: Streamlit Community Cloud

1. Push the `quantlab_app` folder to a GitHub repository.
2. Go to Streamlit Community Cloud.
3. Select the GitHub repository.
4. Set the app entry point to:

```text
app.py
```

5. Confirm the app uses:

```text
requirements.txt
```

6. Deploy.

## Local Run

```powershell
pip install -r requirements.txt
streamlit run app.py
```

Then open:

```text
http://localhost:8501
```

## Render Deployment

Use these settings:

- Environment: Python
- Build command:

```text
pip install -r requirements.txt
```

- Start command:

```text
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

This repository also includes `render.yaml` with the same build and start commands.

## Hugging Face Spaces Deployment

1. Create a new Space.
2. Choose Streamlit as the SDK.
3. Upload:
   - `app.py`
   - `requirements.txt`
   - `data/`
   - `screenshots/`
   - `README.md`
4. The Space will launch the Streamlit app automatically.

## Deployment Checklist

- `app.py` runs locally
- `requirements.txt` contains all dependencies
- `data/sample_prices.csv` is included
- README explains the workflow
- Screenshots are current
- No local absolute paths are required by the app
- Report download works from the browser

## Notes

QuantLab is an analytics and education project. The app should be presented as a decision-support dashboard, not as financial advice.
