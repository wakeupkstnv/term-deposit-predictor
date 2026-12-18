"""Paths, data loading and the feature/split logic shared by training and the app."""

from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "bank-full.csv"
MODEL_DIR = ROOT / "models"
MODEL_PATH = MODEL_DIR / "model.joblib"
INFO_PATH = MODEL_DIR / "model_info.json"

RANDOM_STATE = 42
TEST_SIZE = 0.2


def load_raw() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH, sep=";")


def make_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Return model inputs X and target y (1 = subscribed)."""
    df = df.copy()
    df["was_previously_contacted"] = (df["previous"] > 0).astype(int)
    # duration is excluded: call length is only known after the call ends
    X = df.drop(columns=["y", "duration"])
    y = df["y"].map({"no": 0, "yes": 1})
    return X, y


def split(X: pd.DataFrame, y: pd.Series):
    """Same 80/20 stratified split as the Week 3 notebook."""
    return train_test_split(X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y)
