import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression

df = pd.read_csv("donnees/retards.csv")
X = df[["distance", "trafic"]]
y = df["retard"]
modele = LogisticRegression()
modele.fit(X, y)
joblib.dump(modele, "modele.joblib")
print("modèle enregistré, justesse sur les données :", round(modele.score(X, y), 3))
