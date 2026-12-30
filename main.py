from pathlib import Path
from typing import Dict, Any
import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

MODEL_PATH = Path("spam-model.joblib")
FEATURES_CSV = Path("spam_features.csv")

model = joblib.load(MODEL_PATH)

app = FastAPI(title="SMS Spam Classifier API")


class PredictRequest(BaseModel):
    text: str


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_PATH.name}


@app.get("/sample")
def sample():
    df = pd.read_csv(FEATURES_CSV)
    row = df[df["label"] == "spam"].iloc[0]
    return {"text": str(row["text"]), "actual_label": str(row["label"])}


@app.post("/predict")
def predict(payload: PredictRequest) -> Dict[str, Any]:
    pred = int(model.predict([payload.text])[0])
    prob_spam = float(model.predict_proba([payload.text])[0][1])
    return {
        "prediction": pred,
        "label": "spam" if pred == 1 else "ham",
        "spam_probability": round(prob_spam, 4),
    }