from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sklearn.linear_model import LogisticRegression
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
import numpy as np
import os
import redis

app = FastAPI()

# Trening modelu na zbiorze Iris
iris = load_iris()
X_train, X_test, y_train, y_test = train_test_split(
    iris.data, iris.target, test_size=0.2, random_state=42
)
model = LogisticRegression(max_iter=200)
model.fit(X_train, y_train)
accuracy = model.score(X_test, y_test)

# Redis (opcjonalnie)
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
try:
    r = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)
    r.ping()
    redis_available = True
except Exception:
    redis_available = False


class PredictRequest(BaseModel):
    features: list[float]


@app.get("/")
def root():
    return {"message": "ML Model API - Laboratorium 04 NTPD (Docker)"}


@app.post("/predict")
def predict(data: PredictRequest):
    if len(data.features) != 4:
        raise HTTPException(
            status_code=400,
            detail=f"Wymagane 4 cechy, otrzymano {len(data.features)}"
        )
    X = np.array(data.features).reshape(1, -1)
    prediction = int(model.predict(X)[0])
    proba = model.predict_proba(X)[0]

    result = {
        "prediction": prediction,
        "class_name": iris.target_names[prediction],
        "probabilities": {
            name: round(float(p), 4)
            for name, p in zip(iris.target_names, proba)
        }
    }

    if redis_available:
        r.incr("predict_count")
        result["total_predictions"] = int(r.get("predict_count"))

    return result


@app.get("/info")
def info():
    return {
        "model_type": "LogisticRegression",
        "dataset": "Iris",
        "n_features": 4,
        "feature_names": list(iris.feature_names),
        "classes": list(iris.target_names),
        "accuracy": round(accuracy, 4),
        "redis_connected": redis_available
    }


@app.get("/health")
def health():
    return {"status": "ok"}
