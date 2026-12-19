"""Streamlit app: will this client subscribe to a term deposit?

Run locally:  uv run streamlit run app.py
"""

import streamlit as st

from predictor.store import load_dataset, load_info
from predictor.tabs import charts, game, predict
from predictor.ui import hero, inject_css

st.set_page_config(page_title="Term Deposit Predictor", page_icon="🏦", layout="wide")

inject_css()
hero(load_info()["metrics"], len(load_dataset()))

tab_predict, tab_charts, tab_game = st.tabs(["Predict", "Our data", "Guess game"])

with tab_predict:
    predict.render()

with tab_charts:
    charts.render()

with tab_game:
    game.render()
