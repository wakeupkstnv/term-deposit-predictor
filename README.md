<div align="center">

# 🏦 Term Deposit Predictor

**Will this bank client open a term deposit if we call them?**
A Streamlit app that answers *before* the phone rings.

![Python](https://img.shields.io/badge/Python-3.13-1D1D1F?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.68-1D1D1F?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.10-1D1D1F?logo=scikitlearn&logoColor=white)
![uv](https://img.shields.io/badge/deps-uv-6E6E75)
![Tests](https://img.shields.io/badge/tests-pytest-6E6E75?logo=pytest&logoColor=white)

Final project for *Introduction to Machine Learning*, Group 37.

<img src="docs/screenshots/predict_result.png" alt="Predict tab: client form on the left, model answer with a probability ring on the right" width="900">

</div>

---

## 💡 The idea

Banks sell term deposits by phone. Most calls end in a "no": in the dataset only **11.7%** of
clients said yes. Each call costs an operator's time and the client's patience.

The app takes what the bank knows about a client **before** calling (age, job, balance, loans,
past campaigns) and estimates the chance that the client subscribes. Operators can call the
promising clients first.

> **Honest by design.** The dataset has a `duration` column (length of the call), the strongest
> predictor in it, but it is only known **after** the call ends. Using it would leak the answer,
> so the model never sees it.

<table>
<tr>
<td align="center" width="33%"><b>1 · Predict</b><br><sub>Enter a client, get a verdict, a probability ring and how the client compares with the average.</sub></td>
<td align="center" width="33%"><b>2 · Our data</b><br><sub>Seven interactive charts from the exploratory analysis and the model.</sub></td>
<td align="center" width="33%"><b>3 · Guess game</b><br><sub>Guess real test-set clients yourself and compete with the model.</sub></td>
</tr>
</table>

## 📸 Screenshots

| Our data | Guess game | Phone |
|:---:|:---:|:---:|
| <img src="docs/screenshots/charts.png" alt="Our data tab: KPI cards and a grid of charts" width="340"> | <img src="docs/screenshots/game_reveal.png" alt="Guess game tab: scoreboard, client file and the answer" width="340"> | <img src="docs/screenshots/mobile.png" alt="The app on a phone" width="150"> |

The interface uses a calm "paper" style: light grey page, near-black ink, white glass cards,
black pill buttons, a large Satoshi headline and soft halftone colour blobs. It works on phones too.

## 📊 Infographics

### The data at a glance

![Class balance, subscription rate by previous campaign and by job](docs/figures/insights.png)

- **Imbalance:** about 1 client in 9 says yes, so accuracy on its own tells you little.
- **History matters most:** 65% of clients who bought last time buy again.
- **Who says yes:** students (29%) and retired clients (23%) say yes most often; blue-collar workers (7%) least.

### How good is the model?

<p align="center">
<img src="docs/figures/model_vs_baseline.png" alt="Model metrics compared with always answering no" width="560">
<img src="docs/figures/confusion_matrix.png" alt="Confusion matrix on the test set" width="330">
</p>

| Metric (test set, 9,043 clients) | Value |
|---|---:|
| Accuracy | 0.871 |
| Precision (yes) | 0.423 |
| Recall (yes) | 0.293 |
| F1 (yes) | 0.346 |
| ROC-AUC | 0.681 |

A model that always says "no" is right 88.3% of the time but never finds a single subscriber.
The tree finds **310 of 1,058** subscribers. When it says "yes", it is right **42%** of the time,
which is **3.6×** the base rate of 11.7%. That is the gain for a call list.

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph Offline["Offline · python -m predictor.train"]
        CSV[("data/bank-full.csv<br/>45,211 rows")] --> FE["data.py<br/>features + 80/20 split<br/>(drops duration)"]
        FE --> PIPE["sklearn Pipeline<br/>StandardScaler + OneHotEncoder<br/>→ DecisionTreeClassifier"]
        PIPE --> MODEL[["models/model.joblib"]]
        PIPE --> INFO[["models/model_info.json<br/>metrics + input schema"]]
    end

    subgraph App["Online · streamlit run app.py"]
        STORE["store.py<br/>cached loaders"]
        UI["ui.py<br/>theme, hero, cards, gauge"]
        T1["tabs/predict.py"]
        T2["tabs/charts.py"]
        T3["tabs/game.py"]
        STORE --> T1 & T2 & T3
        UI --> T1 & T2 & T3
    end

    MODEL --> STORE
    INFO --> STORE
    CSV --> STORE
```

The app **never retrains**. It loads the saved pipeline once (`st.cache_resource`). The input
widgets are built from `model_info.json`, so the options always match what the model was
trained on.

### A prediction, step by step

```mermaid
sequenceDiagram
    actor U as Operator
    participant F as Form (predict.py)
    participant P as Pipeline
    participant R as Result card
    U->>F: fills in client or picks an example
    U->>F: presses Predict
    F->>F: builds one row in model column order<br/>(no history → previous=0, pdays=-1)
    F->>P: predict_proba(row)
    P-->>F: P(subscribe)
    F->>R: verdict + ring + "× the average client"
```

## 🚀 Run locally

Needs [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run streamlit run app.py
```

Open <http://localhost:8501>.

| Task | Command |
|---|---|
| Retrain the model | `uv run python -m predictor.train` |
| Run the tests | `uv run pytest` |
| Rebuild the README figures | `uv run --with matplotlib python docs/make_figures.py` |

## 🗂️ Project layout

```
app.py                   Streamlit entry point: hero banner and three tabs
predictor/
  data.py                paths, data loading, features and the train/test split
  train.py               trains the model and saves it
  store.py               cached loaders and colours shared by the tabs
  ui.py                  global CSS, hero banner, KPI cards, probability ring
  tabs/predict.py        tab 1: enter a client, get a prediction
  tabs/charts.py         tab 2: charts from our EDA and the model
  tabs/game.py           tab 3: guess the answer and compare with the model
models/                  model.joblib + model_info.json (metrics and input options)
data/                    bank-full.csv
docs/                    screenshots, figures and the script that draws them
tests/                   smoke tests for the app
.streamlit/config.toml   theme
pyproject.toml, uv.lock  pinned dependencies
```

## ☁️ Deploy

Streamlit Community Cloud: **New app** → this repository → main file `app.py` → Python 3.13.
Dependencies are installed from `uv.lock`.

## 📚 Data

[Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing) dataset, UCI Machine
Learning Repository. Moro, S., Rita, P. and Cortez, P. (2014). CC BY 4.0.
