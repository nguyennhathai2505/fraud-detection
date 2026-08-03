from fastapi import FastAPI, UploadFile, File, HTTPException
import pandas as pd
import numpy as np
import joblib
import io
import uvicorn

app = FastAPI()

try:
    model = joblib.load("model.pkl")
    scaler = joblib.load("scaler.pkl")
    
except:
    model =None
    scaler = None

@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI"}


@app.post("/predict_csv")
async def predict_csv(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Chỉ hỗ trợ file CSV")
    
    content = await file.read()
    try:
        df = pd.read_csv(io.StringIO(content.decode('utf-8')), header=None, sep=';')
    except:
        df = pd.read_csv(io.StringIO(content.decode('utf-8')), header=None)
    
    # Giả sử file có đúng 29 features
    X = df.values[:, :29]  # V1..V28 + Amount
    
    if scaler is not None:
        X_scaled = scaler.transform(X)
    else:
        X_scaled = X
    
    if model is not None:
        predictions = model.predict(X_scaled)
        probabilities = model.predict_proba(X_scaled)[:, 1]
    else:
        # Fallback cho khi chưa train
        predictions = np.zeros(len(df))
        probabilities = np.zeros(len(df))
    
    results = []
    for i, (pred, prob) in enumerate(zip(predictions, probabilities)):
        results.append({
            "row": i+1,
            "prediction": int(pred),
            "fraud_probability": float(prob)
        })
    
    return {"results": results}