# Restaurant Demand Predictor

A Streamlit app that predicts restaurant customer demand using a trained Random Forest model.

## Files in this project

- `streamlit_app.py`: Main Streamlit app (entrypoint for local run and Streamlit Cloud)
- `restaurant_demand_model.pkl`: Trained model used for predictions
- `requirements.txt`: Python dependencies
- `.streamlit/config.toml`: Streamlit configuration
- `.gitignore`: Ignore rules for local/dev artifacts

## Run locally

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the app:

```bash
py -3.11 -m streamlit run streamlit_app.py
```

Recommended on Windows (smoother startup):

```powershell
.\run_local.ps1
```

or double-click `run_local.bat`.

4. Open:

- `http://localhost:8501`

## Deploy on Streamlit Community Cloud

### Required files

This repository already includes all required files:

- `streamlit_app.py`
- `requirements.txt`
- `restaurant_demand_model.pkl`

### Deployment steps

1. Push this project to GitHub.
2. Go to Streamlit Community Cloud.
3. Create a new app and select this repository.
4. Set **Main file path** to:

```text
streamlit_app.py
```

5. Deploy.

## Troubleshooting

### Port already in use (local)

If you see a port error, stop the process using port 8501 or run on another port:

```bash
streamlit run streamlit_app.py --server.port 8502
```

The included `run_local.ps1` script already does this automatically:
- stops stale listeners on port 8501
- starts the app using `.venv311` first (then `.venv` fallback)
- runs in non-headless mode for local development

### Model file not found

Ensure `restaurant_demand_model.pkl` is in the project root (same folder as `streamlit_app.py`).

## Notes

- The app resolves model path relative to `streamlit_app.py`, so it works both locally and on Streamlit Cloud.
- Keep `restaurant_demand_model.pkl` in the repository for deployment.
