import joblib
import pandas as pd
from fastapi import FastAPI

app = FastAPI()
modele = joblib.load("modele.joblib")


@app.get("/prevoir")
def prevoir(distance: float, trafic: float):
    x = pd.DataFrame([[distance, trafic]], columns=["distance", "trafic"])
    proba = modele.predict_proba(x)[0, 1]
    return {"distance": distance, "trafic": trafic, "proba_retard": round(float(proba), 3)}
