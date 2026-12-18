"""Train the Week 3 winning model (Decision Tree) and save it as model.joblib.

Same preprocessing and split as notebooks/G37_Week3_Modelling.ipynb.
Run from the project root:  uv run scripts/train.py
"""

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "bank-full.csv"
MODEL_DIR = ROOT / "models"
RANDOM_STATE = 42

df = pd.read_csv(DATA_PATH, sep=";")
df["was_previously_contacted"] = (df["previous"] > 0).astype(int)

# duration is excluded: call length is only known after the call ends
X = df.drop(columns=["y", "duration"])
y = df["y"].map({"no": 0, "yes": 1})

numeric_columns = list(X.select_dtypes(include="number").columns)
category_columns = list(X.select_dtypes(exclude="number").columns)

preprocessor = ColumnTransformer([
    ("scaling", StandardScaler(), numeric_columns),
    ("encoding", OneHotEncoder(handle_unknown="ignore"), category_columns),
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
)

# Week 3 choice: max_depth=None picked by 5-fold CV on F1 (yes)
model = Pipeline([
    ("prep", preprocessor),
    ("model", DecisionTreeClassifier(max_depth=None, min_samples_leaf=5,
                                     random_state=RANDOM_STATE)),
])
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]
metrics = {
    "model": "Decision Tree (max_depth=None, min_samples_leaf=5)",
    "accuracy": round(accuracy_score(y_test, y_pred), 3),
    "precision_yes": round(precision_score(y_test, y_pred), 3),
    "recall_yes": round(recall_score(y_test, y_pred), 3),
    "f1_yes": round(f1_score(y_test, y_pred), 3),
    "roc_auc": round(roc_auc_score(y_test, y_prob), 3),
    "base_rate_yes": round(float(y.mean()), 3),
}

# Options for the app's input widgets, taken from the data itself
schema = {
    "columns": list(X.columns),
    "categories": {c: sorted(X[c].unique().tolist()) for c in category_columns},
    "numeric": {
        c: {"min": int(X[c].min()), "max": int(X[c].max()), "median": int(X[c].median())}
        for c in numeric_columns
    },
}

MODEL_DIR.mkdir(exist_ok=True)
joblib.dump(model, MODEL_DIR / "model.joblib")
(MODEL_DIR / "model_info.json").write_text(json.dumps({"metrics": metrics, "schema": schema}, indent=2))

print(json.dumps(metrics, indent=2))
print(f"Saved model.joblib and model_info.json to {MODEL_DIR}")
