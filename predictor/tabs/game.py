"""Tab 3: a guessing game. Can a person beat the model on clients it never saw?"""

import random
from html import escape

import pandas as pd
import streamlit as st

from predictor.data import make_features, split
from predictor.store import (MINT, MONTH_NAMES, RED, load_dataset, load_model,
                             pretty)
from predictor.ui import kpi

ANSWER = {0: "did not subscribe", 1: "subscribed"}
GUESS = {0: "Won't subscribe", 1: "Will subscribe"}


@st.cache_data
def client_pool() -> pd.DataFrame:
    """Test-set clients with the real answer and the model's answer."""
    X, y = make_features(load_dataset())
    _, X_test, _, y_test = split(X, y)
    pool = X_test.copy()
    pool["actual"] = y_test
    pool["model"] = load_model().predict(X_test)
    return pool.reset_index(drop=True)


def next_client() -> None:
    """Pick a client: half the rounds a subscriber, half not."""
    pool = client_pool()
    wanted = random.randint(0, 1)
    st.session_state.game_client = random.choice(pool.index[pool["actual"] == wanted].tolist())
    st.session_state.game_guess = None


def guess(value: int) -> None:
    s = st.session_state
    client = client_pool().loc[s.game_client]
    s.game_guess = value
    s.game_rounds += 1
    s.game_you += int(value == client["actual"])
    s.game_model += int(client["model"] == client["actual"])


def reset() -> None:
    s = st.session_state
    s.game_rounds = s.game_you = s.game_model = 0
    next_client()


def client_facts(c: pd.Series) -> list[tuple[str, str]]:
    facts = [
        ("Age", str(c["age"])),
        ("Job", pretty(c["job"])),
        ("Marital status", pretty(c["marital"])),
        ("Education", pretty(c["education"])),
        ("Account balance", f"€{c['balance']:,}"),
        ("Housing loan", pretty(c["housing"])),
        ("Personal loan", pretty(c["loan"])),
        ("Credit in default", pretty(c["default"])),
        ("Contacted by", pretty(c["contact"])),
        ("Date of the call", f"{c['day']} {MONTH_NAMES[c['month']]}"),
        ("Calls this campaign", str(c["campaign"])),
    ]
    if c["previous"] > 0:
        facts += [
            ("Earlier contacts", str(c["previous"])),
            ("Days since last contact", str(c["pdays"])),
            ("Previous campaign", pretty(c["poutcome"])),
        ]
    else:
        facts.append(("Previous campaign", "Never contacted"))
    return facts


def client_card(c: pd.Series) -> str:
    cells = "".join(
        '<div><div style="font-size:0.75rem;letter-spacing:0.05em;text-transform:uppercase;'
        f'color:#6E6E75">{escape(label)}</div>'
        f'<div style="font-size:1.05rem;font-weight:600;color:#1D1D1F">{escape(value)}</div></div>'
        for label, value in client_facts(c)
    )
    return (
        '<div style="background:rgba(255,255,255,.85);border:1px solid rgba(0,0,0,.08);border-radius:22px;'
        'padding:1.25rem 1.5rem;margin-bottom:1rem;box-shadow:0 1px 2px rgba(0,0,0,.04),0 8px 24px rgba(0,0,0,.06)">'
        '<div style="font-size:0.8rem;letter-spacing:0.1em;text-transform:uppercase;color:#6E6E75;'
        'font-weight:600;margin-bottom:0.8rem">Client file</div>'
        '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));'
        f'gap:1rem 1.25rem">{cells}</div></div>'
    )


def reveal_card(c: pd.Series, guessed: int) -> str:
    right = guessed == c["actual"]
    model_right = c["model"] == c["actual"]
    color, tint = (MINT, "#EAF5EF") if right else (RED, "#FBECEC")
    return (
        f'<div class="reveal" style="background:{tint};border:1px solid {color}33;border-radius:20px;'
        'padding:1.25rem 1.5rem;margin:0.5rem 0 1rem">'
        f'<div aria-live="polite" style="font-size:1.6rem;font-weight:800;color:{color}">'
        f'{"✓ Correct" if right else "✗ Wrong"}: this client {ANSWER[c["actual"]]}</div>'
        f'<div style="color:#3A3A3F;margin-top:0.4rem">You said: <b>{GUESS[guessed]}</b></div>'
        f'<div style="color:#3A3A3F">The model said: <b>{GUESS[c["model"]]}</b> '
        f'({"correct" if model_right else "wrong"})</div>'
        '</div>'
    )


def render() -> None:
    s = st.session_state
    if "game_client" not in s:
        reset()

    st.markdown("### Can you beat the model?")
    st.write(
        "Read a real client's details and guess whether they subscribed. Then see "
        "what the model answered for the same client."
    )
    st.caption(
        "Clients come from the test set, which the model never saw in training. "
        "Half of the rounds show a subscriber, so always answering 'no' will not win."
    )

    rounds = s.game_rounds
    m1, m2, m3 = st.columns(3)
    kpi(m1, "Rounds played", str(rounds), "clients from the test set")
    kpi(m2, "You", f"{s.game_you} / {rounds}",
        f"{s.game_you / rounds:.0%} correct" if rounds else "make your first guess")
    kpi(m3, "Model", f"{s.game_model} / {rounds}",
        f"{s.game_model / rounds:.0%} correct" if rounds else "waiting for you")
    if rounds:
        lead = s.game_you - s.game_model
        verdict = ("You are ahead of the model" if lead > 0 else
                   "The model is ahead" if lead < 0 else "It's a tie")
        st.caption(f"**{verdict}** after {rounds} round{'s' if rounds != 1 else ''}.")
    st.write("")

    client = client_pool().loc[s.game_client]
    st.markdown(client_card(client), unsafe_allow_html=True)

    if s.game_guess is None:
        yes, no = st.columns(2)
        yes.button(GUESS[1], on_click=guess, args=(1,), type="primary",
                   width="stretch", key="guess_yes", icon=":material/thumb_up:")
        no.button(GUESS[0], on_click=guess, args=(0,), width="stretch", key="guess_no",
                  icon=":material/thumb_down:")
    else:
        st.markdown(reveal_card(client, s.game_guess), unsafe_allow_html=True)
        nxt, rst = st.columns([3, 1])
        nxt.button("Next client", on_click=next_client, type="primary",
                   width="stretch", key="game_next")
        rst.button("Reset score", on_click=reset, width="stretch", key="game_reset")

    with st.expander("Hints from our data"):
        st.markdown(
            "- A **successful previous campaign** is the best sign: about 65% of "
            "those clients subscribed again.\n"
            "- **Students and retired** clients subscribe most often; blue-collar "
            "workers least.\n"
            "- Clients who were **never contacted before** are the hardest to call, "
            "for people and for the model."
        )
