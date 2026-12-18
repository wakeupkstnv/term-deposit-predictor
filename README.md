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
uv run python -m predictor.train
```

## Tests

```bash
uv run pytest
```

## Project layout

```
app.py                   Streamlit entry point: title and three tabs
predictor/
  data.py                paths, data loading, features and the train/test split
  train.py               trains the model and saves it
  store.py               cached loaders shared by the tabs
  tabs/predict.py        tab 1: enter a client, get a prediction
  tabs/charts.py         tab 2: charts from our EDA and the model
  tabs/game.py           tab 3: guess the answer and compare with the model
models/                  model.joblib + model_info.json (metrics and input options)
data/                    bank-full.csv
tests/                   smoke tests for the app
.streamlit/config.toml   theme
pyproject.toml, uv.lock  pinned dependencies
```

## Deploy

Streamlit Community Cloud: New app → this repository → main file `app.py` → Python 3.13. Dependencies are installed from `uv.lock`.

`duration` (call length) is deliberately not used: it is only known after the call ends.
