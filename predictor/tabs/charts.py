"""Tab 2: the charts from our Week 2 and Week 3 notebooks, rebuilt in Altair."""

import re

import altair as alt
import pandas as pd
import streamlit as st

from predictor.store import GREY, TEAL, load_dataset, load_model, pretty
from predictor.ui import kpi

HEIGHT = 260
YES_NO_COLOURS = alt.Scale(domain=["No", "Yes"], range=[GREY, TEAL])


@st.cache_data
def target_counts() -> pd.DataFrame:
    counts = load_dataset()["y"].value_counts()
    out = counts.rename_axis("subscribed").reset_index(name="clients")
    out["subscribed"] = out["subscribed"].str.capitalize()
    out["share"] = out["clients"] / out["clients"].sum()
    return out


@st.cache_data
def age_groups() -> pd.DataFrame:
    edges = list(range(10, 101, 10))
    labels = [f"{a}–{a + 9}" for a in edges[:-1]]
    groups = pd.cut(load_dataset()["age"], bins=edges, right=False, labels=labels)
    return groups.value_counts(sort=False).rename_axis("age").reset_index(name="clients")


@st.cache_data
def subscription_rate(column: str) -> pd.DataFrame:
    df = load_dataset()
    rate = df.groupby(column)["y"].apply(lambda s: (s == "yes").mean())
    out = rate.rename("rate").reset_index().sort_values("rate", ascending=False)
    out["clients"] = out[column].map(df[column].value_counts())
    out[column] = out[column].map(pretty)
    return out


@st.cache_data
def balance_boxes() -> pd.DataFrame:
    """Box-plot numbers per class, without outliers (like showfliers=False)."""
    rows = []
    for label, balance in load_dataset().groupby("y")["balance"]:
        q1, median, q3 = balance.quantile([0.25, 0.5, 0.75])
        iqr = q3 - q1
        inside = balance[(balance >= q1 - 1.5 * iqr) & (balance <= q3 + 1.5 * iqr)]
        rows.append({"subscribed": label.capitalize(), "low": inside.min(), "q1": q1,
                     "median": median, "q3": q3, "high": inside.max()})
    return pd.DataFrame(rows)


@st.cache_data
def correlations() -> pd.DataFrame:
    corr = load_dataset().select_dtypes(include="number").corr()
    long = corr.rename_axis("a").reset_index().melt("a", var_name="b", value_name="corr")
    long["label"] = long["corr"].map("{:.2f}".format)
    return long


@st.cache_data
def feature_importances(top: int = 10) -> pd.DataFrame:
    model = load_model()
    names = model.named_steps["prep"].get_feature_names_out()
    importances = pd.Series(model.named_steps["model"].feature_importances_, index=names)
    out = importances.sort_values(ascending=False).head(top).rename("importance").reset_index()
    out["feature"] = (out["index"].str.replace("scaling__", "")
                      .str.replace("encoding__", "").str.replace("_", " = ", n=1))
    # was_previously_contacted is numeric: undo the replacement above
    out["feature"] = out["feature"].str.replace("was = previously", "was previously")
    return out[["feature", "importance"]]


def section(title: str, chart: alt.Chart, takeaway: str) -> None:
    key = "card_" + re.sub(r"[^a-z0-9]+", "_", title.lower())
    with st.container(border=True, key=key):
        st.markdown(f"##### {title}")
        st.altair_chart(chart.configure(background="transparent"), width="stretch")
        st.caption(takeaway)


def render() -> None:
    st.markdown("### What 45,211 calls tell us")
    st.caption("Exploratory analysis of a Portuguese bank's marketing campaigns, done "
               "before modelling, plus what the trained tree relies on.")
    df = load_dataset()
    k1, k2, k3, k4 = st.columns(4)
    kpi(k1, "Calls", f"{len(df):,}", "May 2008 to Nov 2010")
    kpi(k2, "Said yes", f"{(df['y'] == 'yes').mean():.1%}", "strong class imbalance")
    kpi(k3, "Median age", f"{int(df['age'].median())}", "years")
    repeat = subscription_rate("poutcome").set_index("poutcome").loc["Success", "rate"]
    kpi(k4, "Previous success", f"{repeat:.0%}", "subscribe again")
    st.write("")

    items: list[tuple[str, alt.Chart, str]] = []
    counts = target_counts()
    items.append((
        "Few clients say yes",
        alt.Chart(counts).mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X("subscribed:N", title="Subscribed to a term deposit",
                    sort=["No", "Yes"], axis=alt.Axis(labelAngle=0)),
            y=alt.Y("clients:Q", title="Clients"),
            color=alt.Color("subscribed:N", scale=YES_NO_COLOURS, legend=None),
            tooltip=["subscribed", alt.Tooltip("clients:Q", format=","),
                     alt.Tooltip("share:Q", format=".1%")],
        ).properties(height=HEIGHT),
        "Only 11.7% of clients subscribed. A model that always answers 'no' is "
        "right 88.3% of the time, so accuracy alone says little.",
    ))

    items.append((
        "Most clients are 30 to 49 years old",
        alt.Chart(age_groups()).mark_bar(color=TEAL, cornerRadiusEnd=4).encode(
            x=alt.X("age:N", title="Age", sort=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("clients:Q", title="Clients"),
            tooltip=["age", alt.Tooltip("clients:Q", format=",")],
        ).properties(height=HEIGHT),
        "The model has many examples of clients aged 30 to 49 and far fewer of "
        "clients over 60.",
    ))

    jobs = subscription_rate("job")
    items.append((
        "Students and retired clients subscribe most often",
        alt.Chart(jobs).mark_bar(color=TEAL, cornerRadiusEnd=4).encode(
            x=alt.X("rate:Q", title="Subscribed", axis=alt.Axis(format="%")),
            y=alt.Y("job:N", title=None, sort="-x"),
            tooltip=["job", alt.Tooltip("rate:Q", format=".1%", title="subscribed"),
                     alt.Tooltip("clients:Q", format=",")],
        ).properties(height=330),
        "About 29% of students and 23% of retired clients subscribed, against "
        "about 7% of blue-collar workers.",
    ))

    outcomes = subscription_rate("poutcome")
    items.append((
        "A previous success is the strongest signal",
        alt.Chart(outcomes).mark_bar(color=TEAL, cornerRadiusEnd=4).encode(
            x=alt.X("poutcome:N", title="Result of the previous campaign", sort="-y",
                    axis=alt.Axis(labelAngle=0)),
            y=alt.Y("rate:Q", title="Subscribed", axis=alt.Axis(format="%")),
            tooltip=["poutcome", alt.Tooltip("rate:Q", format=".1%", title="subscribed"),
                     alt.Tooltip("clients:Q", format=",")],
        ).properties(height=330),
        "About 65% of clients who bought last time subscribed again, against "
        "about 13% of those who refused.",
    ))

    base = alt.Chart(balance_boxes()).encode(
        x=alt.X("subscribed:N", title="Subscribed to a term deposit",
                sort=["No", "Yes"], axis=alt.Axis(labelAngle=0)),
        tooltip=["subscribed", alt.Tooltip("q1:Q", format=",.0f"),
                 alt.Tooltip("median:Q", format=",.0f"), alt.Tooltip("q3:Q", format=",.0f")],
    )
    items.append((
        "Subscribers hold slightly higher balances",
        (
            base.mark_rule(color="#33423F").encode(
                y=alt.Y("low:Q", title="Account balance (EUR)"), y2="high:Q")
            + base.mark_bar(size=90).encode(
                y="q1:Q", y2="q3:Q",
                color=alt.Color("subscribed:N", scale=YES_NO_COLOURS, legend=None))
            + base.mark_tick(color="white", size=90, thickness=3).encode(y="median:Q")
        ).properties(height=330),
        "The median balance is about 700 for subscribers and about 400 for the "
        "rest, but the boxes overlap: balance alone does not separate them.",
    ))

    corr = correlations()
    heat = alt.Chart(corr).encode(
        x=alt.X("a:N", title=None, sort=None, axis=alt.Axis(labelAngle=-40, labelOverlap=False)),
        y=alt.Y("b:N", title=None, sort=None),
    )
    items.append((
        "Numeric features are almost independent",
        (
            heat.mark_rect().encode(
                color=alt.Color("corr:Q", title="Correlation",
                                scale=alt.Scale(scheme="redblue", domain=[-1, 1], reverse=True)),
                tooltip=["a", "b", alt.Tooltip("corr:Q", format=".2f")])
            + heat.mark_text(fontSize=11).encode(
                text="label:N",
                color=alt.condition("abs(datum.corr) > 0.6", alt.value("white"), alt.value("#12211F")))
        ).properties(height=330),
        "The strongest link is between pdays and previous (0.45): both describe "
        "past contacts. Everything else is weak.",
    ))

    items.append((
        "What the model relies on",
        alt.Chart(feature_importances()).mark_bar(color=TEAL, cornerRadiusEnd=4).encode(
            x=alt.X("importance:Q", title="Importance in the decision tree"),
            y=alt.Y("feature:N", title=None, sort="-x", axis=alt.Axis(labelLimit=220)),
            tooltip=["feature", alt.Tooltip("importance:Q", format=".3f")],
        ).properties(height=340),
        "Balance, a previous success, age and day carry most of the tree's "
        "decisions. Day of the month ranking this high is a sign of overfitting.",
    ))

    for start in range(0, len(items), 2):
        chunk = items[start:start + 2]
        cols = st.columns(2, gap="medium") if len(chunk) == 2 else [st.container()]
        for col, item in zip(cols, chunk):
            with col:
                section(*item)
