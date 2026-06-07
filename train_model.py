import pandas as pd
import numpy as np
import joblib
from sklearn.preprocessing import MinMaxScaler
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_squared_error

CSV_PATH = "aapl_us_d_fixed.csv"
LOOK_BACK = 20
MODEL_PATH = "stock_model.pkl"
SCALER_PATH = "scaler.pkl"

def load_and_preprocess_data():
    df = pd.read_csv(CSV_PATH)
    features = ['Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']
    data = df[features].values
    
    scaler = MinMaxScaler()
    scaled_data = scaler.fit_transform(data)
    joblib.dump(scaler, SCALER_PATH)
    
    target_idx = 3 # Close
    
    X, y = [], []
    for i in range(len(scaled_data) - LOOK_BACK):
        # Flatten the 20x6 window into a 120-element 1D array
        window = scaled_data[i : i + LOOK_BACK].flatten()
        X.append(window)
        y.append(scaled_data[i + LOOK_BACK, target_idx])
        
    return np.array(X), np.array(y)

def train_and_save():
    print("Loading data...")
    X, y = load_and_preprocess_data()
    
    train_end = int(0.80 * len(X))
    val_end = int(0.90 * len(X))
    
    X_train, y_train = X[:train_end], y[:train_end]
    X_test, y_test = X[val_end:], y[val_end:]
    
    print(f"Data shapes - Train: {X_train.shape}, Test: {X_test.shape}")
    
    print("Training Artificial Neural Network (MLPRegressor)...")
    model = MLPRegressor(
        hidden_layer_sizes=(128, 64), 
        activation='relu', 
        solver='adam', 
        max_iter=500, 
        early_stopping=True, 
        validation_fraction=0.1, 
        random_state=42,
        verbose=True
    )
    
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    print(f"Test RMSE: {rmse:.6f}")
    
    joblib.dump(model, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    train_and_save()
