"""Tab 1: enter a client and get the model's prediction."""

import pandas as pd
import streamlit as st

from predictor.store import (MINT, MONTH_NAMES, MONTHS, RED, load_info,
                             load_model, pretty)
from predictor.ui import gauge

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


def load_example(name: str) -> None:
    st.session_state.update(EXAMPLES[name])


def result_card(will_subscribe: bool, prob: float, base_rate: float) -> str:
    if will_subscribe:
        color, verdict, advice = MINT, "Will subscribe", "Good candidate for a call."
    else:
        color, verdict, advice = RED, "Will not subscribe", "Low priority for this campaign."
    lift = prob / base_rate if base_rate else 0
    return (
        '<div class="reveal" aria-live="polite" style="background:#FFFFFF;border-radius:20px;'
        'padding:1.2rem 1.3rem;border:1px solid rgba(0,0,0,.08);'
        'box-shadow:0 1px 2px rgba(0,0,0,.04),0 8px 24px rgba(0,0,0,.06)">'
        f'<div style="display:inline-flex;align-items:center;gap:.4rem;font-size:.8rem;color:{color};'
        f'background:{color}14;border-radius:999px;padding:.2rem .7rem;font-weight:600">'
        f'<span style="width:7px;height:7px;border-radius:50%;background:{color}"></span>Prediction</div>'
        f'<div style="font-family:Satoshi,Inter,sans-serif;font-size:2rem;font-weight:700;'
        f'letter-spacing:-0.02em;line-height:1.15;margin-top:.5rem;color:{color}">{verdict}</div>'
        f'<div style="color:#3A3A3F;margin:0.15rem 0 0.6rem">{advice}</div>'
        '<div style="display:flex;align-items:center;gap:.9rem;flex-wrap:wrap">'
        f'{gauge(prob, base_rate, color)}'
        '<div style="flex:1 1 90px;min-width:0">'
        '<div style="font-size:.78rem;color:#6E6E75">Chance of subscribing</div>'
        f'<div class="num" style="font-family:Satoshi,Inter,sans-serif;font-size:2rem;'
        f'font-weight:700;color:#1D1D1F;line-height:1.1">{lift:.1f}×</div>'
        '<div style="font-size:.9rem;color:#3A3A3F;margin-top:.25rem">'
        "the average client&#39;s chance</div>"
        '</div></div>'
        '<div style="font-size:.8rem;color:#6E6E75;margin-top:.6rem">'
        f'Black tick on the ring = average client ({base_rate:.1%} subscribe).</div>'
        '</div>'
    )


def render() -> None:
    model = load_model()
    info = load_info()
    cats = info["schema"]["categories"]
    nums = info["schema"]["numeric"]
    metrics = info["metrics"]

    # Hidden widgets lose their state, so restore defaults on every run
    for key, value in EXAMPLES["Typical client"].items():
        st.session_state.setdefault(key, value)

    form, side = st.columns([3, 2], gap="large")

    with form:
        st.caption("Start from an example, then change any field:")
        ex1, ex2 = st.columns(2)
        for col, name, icon in zip((ex1, ex2), EXAMPLES, (":material/person:", ":material/replay:")):
            col.button(name, on_click=load_example, args=(name,), icon=icon, width="stretch")

        # One st.columns per row, so on a phone the fields stack in reading order
        def row(n: int = 2):
            return st.columns(n)

        with st.container(border=True, key="card_client"):
            st.subheader(":material/badge: Client", anchor=False)
            c1, c2 = row()
            c1.slider("Age", nums["age"]["min"], nums["age"]["max"], key="age")
            c2.selectbox("Job", cats["job"], format_func=pretty, key="job")
            c1, c2 = row()
            c1.selectbox("Marital status", cats["marital"], format_func=pretty, key="marital")
            c2.selectbox("Education", cats["education"], format_func=pretty, key="education")
            c1, c2 = row()
            c1.number_input("Account balance (EUR)", step=100, key="balance",
                            help="Average yearly balance. Can be negative.")
            c2.radio("Has credit in default?", ["no", "yes"], format_func=pretty,
                     horizontal=True, key="default")
            c1, c2 = row()
            c1.radio("Has a housing loan?", ["no", "yes"], format_func=pretty,
                     horizontal=True, key="housing")
            c2.radio("Has a personal loan?", ["no", "yes"], format_func=pretty,
                     horizontal=True, key="loan")

        with st.container(border=True, key="card_campaign"):
            st.subheader(":material/call: This campaign", anchor=False)
            c1, c2 = row()
            c1.selectbox("How the client is contacted", cats["contact"], format_func=pretty,
                         key="contact")
            c2.number_input("Calls to this client so far", min_value=1, step=1, key="campaign",
                            help="Number of contacts during this campaign, including this one.")
            c1, c2 = row()
            c1.selectbox("Month of the call", MONTHS, format_func=MONTH_NAMES.get, key="month")
            c2.slider("Day of the month", 1, 31, key="day")

        with st.container(border=True, key="card_history"):
            st.subheader(":material/history: Previous campaign", anchor=False)
            st.toggle("The bank contacted this client in an earlier campaign", key="contacted_before")
            if st.session_state.contacted_before:
                c1, c2, c3 = row(3)
                c1.number_input("Earlier contacts", min_value=1, step=1, key="previous")
                c2.number_input("Days since last contact", min_value=1, step=1, key="pdays")
                c3.selectbox("Result of that campaign", ["failure", "other", "success"],
                             format_func=pretty, key="poutcome",
                             help="Success means the client bought the product offered last time.")
            else:
                st.caption("New client: no campaign history is used.")

    with side, st.container(key="result_panel"):
        st.markdown("#### :material/insights: Model answer")
        if st.button("Predict", type="primary", width="stretch", key="predict",
                     icon=":material/bolt:"):
            st.session_state.has_predicted = True
        # Once asked, the answer stays and follows every change in the form
        if st.session_state.get("has_predicted"):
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
            st.caption("The answer updates as you change the client.")
        else:
            st.markdown(
                '<div class="placeholder"><div class="big" aria-hidden="true">📞</div>'
                "<b>Fill in the client and press Predict</b><br>"
                "The answer, the chance and how it compares with an average client "
                "appear here.</div>",
                unsafe_allow_html=True,
            )

        with st.expander("About the model", icon=":material/info:"):
            st.write(
                f"**{metrics['model']}** trained on 80% of the Bank Marketing dataset and "
                "tested on the other 20%. The length of the call is not used, because it "
                "is unknown before the call is made."
            )
            cells = "".join(
                f'<div><div style="font-size:.78rem;color:#6E6E75">{name}</div>'
                f'<div class="num" style="font-size:1.35rem;font-weight:700">{value:.3f}</div></div>'
                for name, value in [("Accuracy", metrics["accuracy"]),
                                    ("Precision", metrics["precision_yes"]),
                                    ("Recall", metrics["recall_yes"]), ("F1", metrics["f1_yes"]),
                                    ("ROC-AUC", metrics["roc_auc"])]
            )
            st.markdown('<div style="display:grid;grid-template-columns:repeat(auto-fit,'
                        f'minmax(90px,1fr));gap:.8rem;margin:.4rem 0 .6rem">{cells}</div>',
                        unsafe_allow_html=True)
            st.caption(
                "Precision, recall and F1 are for clients who subscribed. Only 11.7% of "
                "clients subscribe, so the model misses many of them, and its "
                "probabilities are rough."
            )
