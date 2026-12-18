"""Train the Week 3 winning model (Decision Tree) and save it to models/.

Same preprocessing and split as notebooks/G37_Week3_Modelling.ipynb.
Run from the project root:  uv run python -m predictor.train
"""

import json

import joblib
from sklearn.compose import ColumnTransformer
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from predictor.data import (INFO_PATH, MODEL_DIR, MODEL_PATH, RANDOM_STATE,
                            load_raw, make_features, split)


def main() -> None:
    X, y = make_features(load_raw())
    numeric_columns = list(X.select_dtypes(include="number").columns)
    category_columns = list(X.select_dtypes(exclude="number").columns)

    preprocessor = ColumnTransformer([
        ("scaling", StandardScaler(), numeric_columns),
        ("encoding", OneHotEncoder(handle_unknown="ignore"), category_columns),
    ])
    X_train, X_test, y_train, y_test = split(X, y)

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
    joblib.dump(model, MODEL_PATH)
    INFO_PATH.write_text(json.dumps({"metrics": metrics, "schema": schema}, indent=2))

    print(json.dumps(metrics, indent=2))
    print(f"Saved model.joblib and model_info.json to {MODEL_DIR}")


if __name__ == "__main__":
    main()
