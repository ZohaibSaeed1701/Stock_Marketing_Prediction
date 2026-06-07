import os, sys
import numpy as np, pandas as pd
import joblib

# Paths (adjust if needed)
MODEL_PATH = "stock_model.pkl"
SCALER_PATH = "scaler.pkl"
CSV_PATH = "aapl_us_d_fixed.csv"

# Load model and scaler
if not os.path.exists(MODEL_PATH) or not os.path.exists(SCALER_PATH):
    print("Model or scaler not found. Ensure they are in the project root.")
    sys.exit(1)
model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)

# Load CSV
if not os.path.exists(CSV_PATH):
    print(f"CSV file not found at {CSV_PATH}")
    sys.exit(1)

df = pd.read_csv(CSV_PATH)
# Ensure we have at least 21 rows (20 for input + 1 for actual next close)
if len(df) < 21:
    print("CSV does not contain enough rows for verification.")
    sys.exit(1)

# Take the last 20 rows as input (excluding the very last row which will be the "actual" next day)
input_df = df.iloc[-21:-1]  # rows -21 .. -2 inclusive -> 20 rows
# Build list of lists in the order expected by the model: [Open, High, Low, Close, Adj Close, Volume]
input_data = input_df[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].values.tolist()

# Convert to numpy and scale
input_array = np.array(input_data)
scaled_input = scaler.transform(input_array)
flattened = scaled_input.flatten().reshape(1, -1)

# Predict (scaled) and inverse‑transform to real price
scaled_pred = model.predict(flattened)[0]
# The scaler expects a full 6‑feature vector; we place the prediction at the index of "Close" (3)
dummy = np.zeros(6)
dummy[3] = scaled_pred
real_pred = scaler.inverse_transform([dummy])[0][3]

print(f"Predicted next‑day Close price: {real_pred:.4f}")
# Actual next‑day Close (the last row of the CSV)
actual_close = df.iloc[-1]["Close"]
print(f"Actual next‑day Close price (from CSV): {actual_close:.4f}")

# Simple sanity check
if abs(real_pred - actual_close) > 5.0:
    print("⚠️ Large difference – model may be mis‑scaled or input ordering is wrong.")
else:
    print("✅ Prediction is in a reasonable range.")
