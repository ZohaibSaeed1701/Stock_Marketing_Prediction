from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List
import numpy as np
import joblib
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Stock Prediction API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory="frontend", html=True), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open(os.path.join("frontend", "index.html"), "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read(), status_code=200)


MODEL_PATH = "stock_model.pkl"
SCALER_PATH = "scaler.pkl"

model = None
scaler = None
target_idx = 3  # The index of 'Close' in our features

@app.on_event("startup")
def load_assets():
    global model, scaler
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)
        print("Model and Scaler loaded successfully.")
    else:
        print("Warning: Model or Scaler not found. Prediction will not work.")

class PredictionInput(BaseModel):
    # Expecting a list of 20 days.
    # Each day is a list of 6 floats: [Open, High, Low, Close, Adj Close, Volume]
    data: List[List[float]]

@app.post("/predict")
def predict(input_data: PredictionInput):
    global model, scaler
    if model is None or scaler is None:
        raise HTTPException(status_code=500, detail="Model or Scaler not loaded.")
    
    # Validate input length
    if len(input_data.data) != 20:
        raise HTTPException(status_code=400, detail="Input must contain exactly 20 days of data.")
    
    # Convert to numpy array
    input_array = np.array(input_data.data)
    
    if input_array.shape != (20, 6):
        raise HTTPException(status_code=400, detail="Each day must contain exactly 6 features: [Open, High, Low, Close, Adj Close, Volume].")
    
    # Scale input
    scaled_input = scaler.transform(input_array)
    
    # Reshape for MLP: flatten the 20x6 to 120 features
    flattened_input = scaled_input.flatten().reshape(1, -1)
    
    # Predict
    scaled_prediction = model.predict(flattened_input)[0]
    
    # To inverse transform, we need to create a dummy array matching the scaler's expected shape (6 features)
    dummy = np.zeros(6)
    dummy[target_idx] = scaled_prediction
    
    # Inverse transform and extract the target
    real_prediction = scaler.inverse_transform([dummy])[0][target_idx]
    
    return {
        "predicted_close_price": float(real_prediction)
    }


