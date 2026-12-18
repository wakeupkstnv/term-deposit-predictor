"""Streamlit app: will this client subscribe to a term deposit?

Run locally:  uv run streamlit run app.py
"""

import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

MODEL_DIR = Path(__file__).resolve().parent / "models"

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun",
          "jul", "aug", "sep", "oct", "nov", "dec"]
MONTH_NAMES = dict(zip(MONTHS, [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]))
LABELS = {"admin.": "Administrative", "self-employed": "Self-employed",
          "blue-collar": "Blue-collar", "unknown": "Not recorded"}

# Two ready-made clients for a quick demo; the first is also the starting state
EXAMPLES = {
    "Typical client": dict(
        age=39, job="management", marital="married", education="secondary",
        balance=450, default="no", housing="yes", loan="no",
        contact="cellular", campaign=2, month="may", day=16,
        contacted_before=False, previous=1, pdays=180, poutcome="failure",
    ),
    "Returning customer": dict(
        age=62, job="retired", marital="married", education="secondary",
        balance=2500, default="no", housing="no", loan="no",
        contact="cellular", campaign=1, month="oct", day=12,
        contacted_before=True, previous=2, pdays=90, poutcome="success",
    ),
}

st.set_page_config(page_title="Term Deposit Predictor", page_icon="🏦", layout="centered")


@st.cache_resource
def load_model():
    return joblib.load(MODEL_DIR / "model.joblib")


@st.cache_data
def load_info():
    return json.loads((MODEL_DIR / "model_info.json").read_text())


def pretty(value: str) -> str:
    return LABELS.get(value, value.capitalize())


def load_example(name: str) -> None:
    st.session_state.update(EXAMPLES[name])


def result_card(will_subscribe: bool, prob: float, base_rate: float) -> str:
    if will_subscribe:
        color, tint = "#0F766E", "#E7F6F3"
        verdict, advice = "Will subscribe", "Good candidate for a call."
    else:
        color, tint = "#B42318", "#FDEEEC"
        verdict, advice = "Will not subscribe", "Low priority for this campaign."
    return (
        f'<div style="background:{tint};border-left:6px solid {color};border-radius:12px;'
        'padding:1.25rem 1.5rem;margin:0.5rem 0 1rem">'
        '<div style="display:flex;justify-content:space-between;align-items:flex-end;'
        'flex-wrap:wrap;gap:0.75rem">'
        '<div><div style="font-size:0.8rem;letter-spacing:0.06em;text-transform:uppercase;'
        'color:#4B5B58">Prediction</div>'
        f'<div style="font-size:1.9rem;font-weight:700;line-height:1.2;color:{color}">{verdict}</div>'
        f'<div style="color:#33423F;margin-top:0.2rem">{advice}</div></div>'
        '<div style="text-align:right"><div style="font-size:0.8rem;letter-spacing:0.06em;'
        'text-transform:uppercase;color:#4B5B58">Chance of subscribing</div>'
        f'<div style="font-size:1.9rem;font-weight:700;line-height:1.2;color:#12211F">{prob:.0%}</div></div>'
        '</div>'
        '<div style="position:relative;height:10px;background:#FFFFFF;border-radius:999px;margin-top:1.1rem">'
        f'<div style="width:{prob * 100:.1f}%;height:100%;background:{color};border-radius:999px"></div>'
        f'<div style="position:absolute;left:{base_rate * 100:.1f}%;top:-4px;width:2px;height:18px;'
        'background:#12211F"></div></div>'
        f'<div style="font-size:0.85rem;color:#4B5B58;margin-top:0.5rem">'
        f'The black mark is the average client: {base_rate:.1%} subscribe.</div>'
        '</div>'
    )


model = load_model()
info = load_info()
cats = info["schema"]["categories"]
nums = info["schema"]["numeric"]
metrics = info["metrics"]

# Hidden widgets lose their state, so restore defaults on every run
for key, value in EXAMPLES["Typical client"].items():
    st.session_state.setdefault(key, value)

st.title("🏦 Term Deposit Predictor")
st.write(
    "Enter a bank client's details to predict whether they will **subscribe to a "
    "term deposit** if the bank calls them. Trained on 45,211 past marketing calls."
)

st.caption("Start from an example, then change any field:")
ex1, ex2 = st.columns(2)
for col, name in zip((ex1, ex2), EXAMPLES):
    col.button(name, on_click=load_example, args=(name,), width="stretch")

with st.container(border=True):
    st.subheader("1 · Client")
    c1, c2 = st.columns(2)
    c1.slider("Age", nums["age"]["min"], nums["age"]["max"], key="age")
    c2.selectbox("Job", cats["job"], format_func=pretty, key="job")
    c1.selectbox("Marital status", cats["marital"], format_func=pretty, key="marital")
    c2.selectbox("Education", cats["education"], format_func=pretty, key="education")
    c1.number_input("Account balance (EUR)", nums["balance"]["min"], nums["balance"]["max"],
                    step=100, key="balance", help="Average yearly balance. Can be negative.")
    c2.radio("Has credit in default?", ["no", "yes"], format_func=pretty,
             horizontal=True, key="default")
    c1.radio("Has a housing loan?", ["no", "yes"], format_func=pretty,
             horizontal=True, key="housing")
    c2.radio("Has a personal loan?", ["no", "yes"], format_func=pretty,
             horizontal=True, key="loan")

with st.container(border=True):
    st.subheader("2 · This campaign")
    c1, c2 = st.columns(2)
    c1.selectbox("How the client is contacted", cats["contact"], format_func=pretty, key="contact")
    c2.number_input("Calls to this client so far", nums["campaign"]["min"],
                    nums["campaign"]["max"], key="campaign",
                    help="Number of contacts during this campaign, including this one.")
    c1.selectbox("Month of the call", MONTHS, format_func=MONTH_NAMES.get, key="month")
    c2.slider("Day of the month", 1, 31, key="day")

with st.container(border=True):
    st.subheader("3 · Previous campaign")
    st.toggle("The bank contacted this client in an earlier campaign", key="contacted_before")
    if st.session_state.contacted_before:
        c1, c2, c3 = st.columns(3)
        c1.number_input("Earlier contacts", 1, nums["previous"]["max"], key="previous")
        c2.number_input("Days since last contact", 1, nums["pdays"]["max"], key="pdays")
        c3.selectbox("Result of that campaign", ["failure", "other", "success"],
                     format_func=pretty, key="poutcome",
                     help="Success means the client bought the product offered last time.")
    else:
        st.caption("New client: no campaign history is used.")

if st.button("Predict", type="primary", width="stretch", key="predict"):
    s = st.session_state
    if s.contacted_before:
        previous, pdays, poutcome = s.previous, s.pdays, s.poutcome
    else:
        previous, pdays, poutcome = 0, -1, "unknown"

    row = pd.DataFrame([{
        "age": s.age, "job": s.job, "marital": s.marital, "education": s.education,
        "default": s.default, "balance": s.balance, "housing": s.housing, "loan": s.loan,
        "contact": s.contact, "day": s.day, "month": s.month, "campaign": s.campaign,
        "pdays": pdays, "previous": previous, "poutcome": poutcome,
        "was_previously_contacted": int(previous > 0),
    }])[info["schema"]["columns"]]

    prob = float(model.predict_proba(row)[0, 1])
    will_subscribe = bool(model.predict(row)[0])
    st.markdown(result_card(will_subscribe, prob, metrics["base_rate_yes"]),
                unsafe_allow_html=True)

with st.expander("About the model"):
    st.write(
        f"**{metrics['model']}** trained on 80% of the Bank Marketing dataset and "
        "tested on the other 20%. The length of the call is not used, because it "
        "is unknown before the call is made."
    )
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Accuracy", metrics["accuracy"])
    m2.metric("Precision", metrics["precision_yes"])
    m3.metric("Recall", metrics["recall_yes"])
    m4.metric("F1", metrics["f1_yes"])
    m5.metric("ROC-AUC", metrics["roc_auc"])
    st.caption(
        "Precision, recall and F1 are for clients who subscribed. Only 11.7% of "
        "clients subscribe, so the model misses many of them, and its "
        "probabilities are rough."
    )
