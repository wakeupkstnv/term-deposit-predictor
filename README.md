# Term Deposit Predictor

Streamlit app that predicts whether a bank client will subscribe to a term deposit, before the call is made. Final project for Introduction to Machine Learning, Group 37.

- **Data:** [Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing) (`bank-full.csv`, 45,211 records, 11.7% subscribed)
- **Model:** Decision Tree inside a scikit-learn `Pipeline` (scaling + one-hot encoding), saved to `models/model.joblib`
- **Test scores:** accuracy 0.871, precision 0.423, recall 0.293, F1 0.346 (for the `yes` class)

## Run locally

Needs [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run streamlit run app.py
```

## Retrain the model

The app only loads the saved model. To rebuild it from the data:

```bash
uv run scripts/train.py
```

## Tests

```bash
uv run pytest
```

## Project layout

```
app.py                 Streamlit app (entry point)
scripts/train.py       trains the model and saves it
models/                model.joblib + model_info.json (metrics and input options)
data/                  bank-full.csv
tests/                 smoke tests for the app
.streamlit/config.toml theme
pyproject.toml, uv.lock  pinned dependencies
```

## Deploy

Streamlit Community Cloud: New app → this repository → main file `app.py` → Python 3.13. Dependencies are installed from `uv.lock`.

`duration` (call length) is deliberately not used: it is only known after the call ends.
