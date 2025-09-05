# Sentinel Starter Repo (demo)

This starter repo contains a minimal FastAPI backend (`main.py`) and a simple frontend (`frontend/index.html`) that demonstrates the
tightly-scoped wireframe flow for the hackathon submission: input -> analyze -> result -> verify DID / announce hash.

## Quick steps to run (local)

1. Create virtualenv and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Start the backend (this also serves the frontend):
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

3. Open http://localhost:8000 in your browser. Use the sample buttons and click Analyze to see deterministic demo outputs.

## Notes
- This is a demo stub: analysis is deterministic and seeded for quick prototyping.
- Endpoints:
  - `POST /api/analyze` (form-data: input_type, input_text, advisor_id)
  - `POST /api/verify/did` (form-data: advisor_id)
  - `POST /api/verify/announcement` (form-data: text)

## Files
- `main.py` - FastAPI backend
- `frontend/index.html` - Demo frontend
- `requirements.txt` - Python deps
