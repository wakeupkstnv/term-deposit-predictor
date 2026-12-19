"""Cached loaders and display helpers used by the app's tabs."""

import json

import joblib
import pandas as pd
import streamlit as st

from predictor.data import INFO_PATH, MODEL_PATH, load_raw

TEAL = "#0F766E"
RED = "#B42318"
GREY = "#94A3B8"
INK = "#0B1F1D"
MUTED = "#5B6B68"

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun",
          "jul", "aug", "sep", "oct", "nov", "dec"]
MONTH_NAMES = dict(zip(MONTHS, [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]))
LABELS = {"admin.": "Administrative", "self-employed": "Self-employed",
          "blue-collar": "Blue-collar", "unknown": "Not recorded"}


@st.cache_resource
def load_model():
    """The saved pipeline. Loaded once; the app never retrains it."""
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_info() -> dict:
    return json.loads(INFO_PATH.read_text())


@st.cache_data
def load_dataset() -> pd.DataFrame:
    return load_raw()


def pretty(value: str) -> str:
    return LABELS.get(value, value.capitalize())
