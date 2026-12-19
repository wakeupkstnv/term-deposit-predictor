"""Shared look of the app: global CSS, the hero banner and small HTML pieces."""

import math
from html import escape

import streamlit as st

from predictor.store import INK, MUTED

CSS = """
<style>
:root {
  --ink: #0B1F1D; --muted: #5B6B68; --teal: #0F766E; --teal-2: #14B8A6;
  --red: #B42318; --line: #E3EAE8; --soft: #F4F8F7;
}
.block-container { max-width: 1180px; padding-top: 2.2rem; padding-bottom: 4rem; }
[data-testid="stHeader"] { background: transparent; }
h1, h2, h3 { text-wrap: balance; letter-spacing: -0.01em; }
[data-testid="stMetricValue"], .num { font-variant-numeric: tabular-nums; }

/* Tabs: pill style */
[data-testid="stTabs"] [role="tablist"] {
  gap: 0.4rem; border-bottom: none; background: var(--soft);
  padding: 0.35rem; border-radius: 14px; width: fit-content;
}
[data-testid="stTabs"] [role="tab"] {
  padding: 0.45rem 1.1rem; border-radius: 10px; height: auto;
  transition: background-color .15s ease, color .15s ease;
}
[data-testid="stTabs"] [role="tab"] p { font-weight: 600; font-size: 0.98rem; }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  background: #FFFFFF; box-shadow: 0 1px 3px rgba(11,31,29,.12);
}
[data-testid="stTabs"] [role="tab"]:focus-visible { outline: 2px solid var(--teal); outline-offset: 2px; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none; }

/* Bordered containers become soft cards */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) {
  border-radius: 16px;
}
.st-key-result_panel {
  position: sticky; top: 1rem; background: var(--soft); border-radius: 18px;
  padding: 1.25rem 1.25rem 1rem; border: 1px solid var(--line);
}
.stButton button { border-radius: 12px; font-weight: 600; min-height: 2.9rem; }

.hero {
  position: relative; overflow: hidden; border-radius: 22px; padding: 2.2rem 2.4rem 2rem;
  background: radial-gradient(1200px 400px at 85% -20%, rgba(20,184,166,.45), transparent 60%),
              linear-gradient(135deg, #062A27 0%, #0B3D38 55%, #0F766E 100%);
  color: #ECFDF8; margin-bottom: 1.4rem;
}
.hero .eyebrow { font-size: .78rem; letter-spacing: .14em; text-transform: uppercase; opacity: .75; }
.hero h1 { color: #FFFFFF; font-size: 2.6rem; line-height: 1.1; margin: .35rem 0 .6rem; padding: 0; }
.hero p { color: #CFEDE7; font-size: 1.05rem; max-width: 680px; margin: 0; }
.hero .chips { display: flex; flex-wrap: wrap; gap: .6rem; margin-top: 1.4rem; }
.hero .chip {
  background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.16);
  border-radius: 12px; padding: .55rem .9rem; min-width: 120px;
}
.hero .chip b { display: block; font-size: 1.35rem; color: #FFFFFF; font-variant-numeric: tabular-nums; }
.hero .chip span { font-size: .78rem; color: #BFE3DC; }
.hero svg.deco { position: absolute; right: -30px; bottom: -40px; opacity: .14; }

.kpi {
  background: #FFFFFF; border: 1px solid var(--line); border-radius: 16px; padding: 1rem 1.1rem;
}
.kpi .label { font-size: .75rem; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
.kpi .value { font-size: 1.7rem; font-weight: 700; color: var(--ink); font-variant-numeric: tabular-nums; }
.kpi .sub { font-size: .85rem; color: var(--muted); }

.placeholder {
  border: 2px dashed #C9D6D3; border-radius: 16px; padding: 1.6rem 1.2rem; text-align: center;
  color: var(--muted); background: #FFFFFF;
}
.placeholder .big { font-size: 2rem; }

@media (prefers-reduced-motion: no-preference) {
  .gauge-arc { animation: grow .7s cubic-bezier(.2,.8,.2,1) both; }
  @keyframes grow { from { stroke-dashoffset: var(--full); } }
}
</style>
"""

DECO = (
    '<svg class="deco" width="320" height="220" viewBox="0 0 320 220" aria-hidden="true">'
    '<g fill="#FFFFFF">'
    + "".join(
        f'<rect x="{20 + i * 42}" y="{200 - h}" width="28" height="{h}" rx="6"/>'
        for i, h in enumerate([50, 80, 65, 120, 150, 110, 190])
    )
    + "</g></svg>"
)


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def hero(metrics: dict, rows: int) -> None:
    chips = [
        (f"{rows:,}", "past marketing calls"),
        (f"{metrics['base_rate_yes']:.1%}", "said yes"),
        ("16", "features, no call length"),
        (f"{metrics['roc_auc']:.2f}", "ROC-AUC on test set"),
    ]
    chip_html = "".join(
        f'<div class="chip"><b>{escape(v)}</b><span>{escape(t)}</span></div>' for v, t in chips
    )
    st.markdown(
        '<div class="hero">'
        f"{DECO}"
        '<div class="eyebrow">Machine learning · Bank marketing</div>'
        "<h1>Term Deposit Predictor</h1>"
        "<p>Will this client open a term deposit if the bank calls? Enter the client, "
        "get the model's answer before the phone rings.</p>"
        f'<div class="chips">{chip_html}</div>'
        "</div>",
        unsafe_allow_html=True,
    )


def kpi(col, label: str, value: str, sub: str = "") -> None:
    col.markdown(
        f'<div class="kpi"><div class="label">{escape(label)}</div>'
        f'<div class="value">{escape(value)}</div>'
        f'<div class="sub">{escape(sub)}</div></div>',
        unsafe_allow_html=True,
    )


def gauge(prob: float, base_rate: float, color: str) -> str:
    """Ring chart with the probability in the middle and a tick at the base rate."""
    r, c = 62, 80
    full = 2 * 3.14159 * r
    dash = full * prob
    angle = 2 * math.pi * base_rate - math.pi / 2
    tx1, ty1 = c + (r - 13) * math.cos(angle), c + (r - 13) * math.sin(angle)
    tx2, ty2 = c + (r + 13) * math.cos(angle), c + (r + 13) * math.sin(angle)
    return (
        f'<svg width="132" height="132" viewBox="0 0 160 160" role="img" '
        f'aria-label="Chance of subscribing {prob:.0%}, average client {base_rate:.1%}">'
        f'<circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="#FFFFFF" stroke-width="16"/>'
        f'<circle class="gauge-arc" cx="{c}" cy="{c}" r="{r}" fill="none" stroke="{color}" '
        f'stroke-width="16" stroke-linecap="round" stroke-dasharray="{dash:.1f} {full:.1f}" '
        f'style="--full:{dash:.1f}" transform="rotate(-90 {c} {c})"/>'
        f'<line x1="{tx1:.1f}" y1="{ty1:.1f}" x2="{tx2:.1f}" y2="{ty2:.1f}" '
        f'stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
        f'<text x="{c}" y="{c + 4}" text-anchor="middle" font-size="30" font-weight="800" '
        f'fill="{INK}" style="font-variant-numeric:tabular-nums">{prob:.0%}</text>'
        f'<text x="{c}" y="{c + 24}" text-anchor="middle" font-size="11" fill="{MUTED}">'
        "chance</text></svg>"
    )
