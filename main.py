import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# ... rest of your imports (fastapi, pandas, etc.) follow below ...
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
import pandas as pd
import easyocr
from ultralytics import YOLO
from thefuzz import process, fuzz
from PIL import Image
import io
import numpy as np

app = FastAPI()

# --- 1. LOAD RESOURCES ---
try:
    df = pd.read_csv('banned_comet.csv')
    df.columns = df.columns.str.strip()
    BANNED_NAMES = df['Drugs Name'].dropna().astype(str).tolist()
    print("✅ Database Loaded")
except:
    BANNED_NAMES = []
    print("❌ Database Error")

try:
    model = YOLO("best.pt")
    print("✅ YOLO Model Loaded")
except:
    model = None
    print("⚠️ YOLO Model Not Found")

reader = easyocr.Reader(['en'])

@app.post("/analyze")
async def analyze_medicine(file: UploadFile = File(...)):
    image_bytes = await file.read()
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    image_np = np.array(image)

    # Variables to track findings
    found_banned = False
    found_counterfeit = False
    found_authentic = False
    details_msg = []

    # --- A. VISUAL CHECK (YOLO) ---
    if model:
        # We only care if confidence is > 50%
        results = model(image, conf=0.5)
        
        for result in results:
            for box in result.boxes:
                # Check what the AI saw
                cls_id = int(box.cls[0])
                label = model.names[cls_id].lower() # e.g., 'counterfeit' or 'real'
                
                if 'counterfeit' in label or 'fake' in label:
                    found_counterfeit = True
                    details_msg.append("Visual AI detected packaging defects.")
                elif 'authentic' in label or 'real' in label:
                    found_authentic = True

    # --- B. TEXT CHECK (DATABASE) ---
    text_list = reader.readtext(image_np, detail=0)
    full_text = " ".join(text_list).lower()
    match = process.extractOne(full_text, BANNED_NAMES, scorer=fuzz.token_set_ratio)
    
    if match and match[1] > 85:
        found_banned = True
        details_msg.append(f"Medicine name '{match[0]}' is in the Govt Banned List.")

    # --- C. FUSION LOGIC (The Final Verdict) ---
    
    # CASE 1: DANGER
    if found_banned or found_counterfeit:
        final_verdict = "⚠️ It has chances of being BANNED or COUNTERFEIT"
        color = "red"
    
    # CASE 2: SAFE
    elif found_authentic and not found_banned:
        final_verdict = "✅ You can take it. It is SAFE and AUTHENTIC"
        color = "green"
        
    # CASE 3: UNCERTAIN (No defects, but AI didn't explicitly see 'Real' tag either)
    else:
        final_verdict = "ℹ️ No defects found, but authenticity unverified."
        details_msg.append("AI did not find specific 'Authentic' markers, but text is safe.")
        color = "orange"

    return JSONResponse(content={
        "verdict": final_verdict,
        "color": color,
        "details": details_msg
    })