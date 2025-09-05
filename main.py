from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import hashlib, json, os, base64

app = FastAPI(title='Sentinel Starter API')

# Helper deterministic score based on input content
def deterministic_score(text: str) -> float:
    if not text:
        return 0.05
    t = text.lower()
    if 'fake' in t or 'promo' in t or 'guaranteed' in t:
        return 0.92
    if 'verified' in t or 'official' in t:
        return 0.12
    # deterministic pseudo-random from hash
    h = hashlib.sha256(text.encode('utf-8')).hexdigest()
    # take first 8 hex, convert to int
    v = int(h[:8], 16)
    score = (v % 80) / 100.0 + 0.05  # range approx 0.05..0.84
    return round(score, 2)

# Seeded DID registry for demo
DID_REGISTRY = {
    "did:sentinel:abcd-1234": {"name":"Verified Advisor Pvt Ltd","registered_on":"2024-10-01","status":"verified"},
    "did:sentinel:unv-9999": {"name":"Unverified Person","registered_on":None,"status":"unverified"}
}

# Seeded announcement hash DB (sha256 -> metadata)
ANNOUNCE_DB = {
    # hash of string "official release"
}

# Prepopulate ANNOUNCE_DB
ANNOUNCE_DB[hashlib.sha256(b"official release").hexdigest()] = {"issuer":"Acme Corp","timestamp":"2025-09-01T08:00:00Z"}

@app.post('/api/analyze')
async def analyze(input_type: str = Form(...), input_text: str = Form(''), advisor_id: str = Form('')):
    """Analyze endpoint accepts form-data:
       - input_type: 'url' or 'text' or 'file'
       - input_text: text or URL (for demo we treat as text)
       - advisor_id: optional DID-like id
    """
    # For uploaded files, the frontend posts as base64 string into input_text for simplicity
    score = deterministic_score(input_text)
    label = 'Low' if score < 0.4 else ('Medium' if score < 0.7 else 'High')
    reasons = []
    if score > 0.7:
        reasons = ["Impersonation keywords detected", "Author account likely new", "Promotional language: 'guaranteed' or 'buy now'"]
    elif score > 0.4:
        reasons = ["Mild promotional language", "Needs human review"] 
    else:
        reasons = ["No strong signals detected"]

    evidence = [
        {"timestamp":"2025-09-04T12:03:00Z","text":input_text[:200],"platform":"demo"}
    ]

    did_status = 'unknown'
    if advisor_id:
        did_status = DID_REGISTRY.get(advisor_id, {}).get('status','unverified')

    announcement_hash = None
    # simple detection if input_text contains 'official release' then return announcement hash
    if 'official release' in input_text.lower():
        h = hashlib.sha256(b"official release").hexdigest()
        announcement_hash = h

    return JSONResponse({
        "risk_score": score,
        "risk_label": label,
        "reasons": reasons,
        "evidence": evidence,
        "did_status": did_status,
        "announcement_hash": announcement_hash
    })

@app.post('/api/verify/did')
async def verify_did(advisor_id: str = Form(...)):
    record = DID_REGISTRY.get(advisor_id)
    if not record:
        return JSONResponse({"advisor_id":advisor_id,"status":"unverified","message":"No record found in demo DID registry."})
    return JSONResponse({"advisor_id":advisor_id,"status":record['status'],"metadata":record})

@app.post('/api/verify/announcement')
async def verify_announcement(text: str = Form(...)):
    h = hashlib.sha256(text.encode('utf-8')).hexdigest()
    rec = ANNOUNCE_DB.get(h)
    if not rec:
        return JSONResponse({"found":False,"hash":h})
    return JSONResponse({"found":True,"hash":h,"metadata":rec})

# Simple healthcheck
@app.get('/api/health')
async def health():
    return {"status":"ok"}

# Serve frontend static files
app.mount('/', StaticFiles(directory='frontend', html=True), name='frontend')

