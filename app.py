"""Streamlit app: will this client subscribe to a term deposit?

Run locally:  uv run streamlit run app.py
"""

import streamlit as st

from predictor.tabs import charts, game, predict

st.set_page_config(page_title="Term Deposit Predictor", page_icon="🏦", layout="centered")

st.title("🏦 Term Deposit Predictor")
st.write(
    "Enter a bank client's details to predict whether they will **subscribe to a "
    "term deposit** if the bank calls them. Trained on 45,211 past marketing calls."
)

tab_predict, tab_charts, tab_game = st.tabs(["Predict", "Our data", "Guess game"])

with tab_predict:
    predict.render()

with tab_charts:
    charts.render()

with tab_game:
    game.render()
