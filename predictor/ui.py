"""Shared look of the app: global CSS, the hero and small HTML pieces.

The style follows a calm "paper" look: light grey page, near-black ink, white glass
cards, black pill buttons, a large display headline and soft halftone colour blobs.
"""

import math
from html import escape

import streamlit as st

from predictor.store import INK, MUTED

CSS = """
<style>
@import url('https://api.fontshare.com/v2/css?f[]=satoshi@500,700,900&display=swap');
:root {
  --paper: #F2F2F4; --paper-2: #FBFBFC; --ink: #1D1D1F; --ink-2: #3A3A3F; --muted: #6E6E75;
  --hair: rgba(0,0,0,.08); --mint: #00663F; --coral: #A11212; --brand: #114681;
  --drop: 0 1px 2px rgba(0,0,0,.04), 0 8px 24px rgba(0,0,0,.06);
  --drop-hover: 0 1px 3px rgba(0,0,0,.05), 0 12px 32px rgba(0,0,0,.10);
  --display: 'Satoshi', 'Inter', system-ui, sans-serif;
  --ease: cubic-bezier(.22,1,.36,1);
}

/* Halftone colour blobs behind everything */
.stApp { background: var(--paper); }
.blobs { position: fixed; inset: 0; z-index: -2; pointer-events: none; overflow: hidden; }
.blob {
  position: absolute; width: 46vw; height: 46vw; border-radius: 50%;
  background-image: radial-gradient(circle, var(--c) 1.25px, transparent 1.75px);
  background-size: 9px 9px;
  -webkit-mask-image: radial-gradient(closest-side, #000 0%, rgba(0,0,0,.35) 55%, transparent 100%);
  mask-image: radial-gradient(closest-side, #000 0%, rgba(0,0,0,.35) 55%, transparent 100%);
  opacity: .55;
}
.blob.b1 { --c: #E83EA0; left: 27vw; top: -22vw; }
.blob.b2 { --c: #4078F0; left: -18vw; top: 12vh; }
.blob.b3 { --c: #FA6E3C; right: -18vw; top: 18vh; }
.blob.b4 { --c: #28B478; left: 2vw; bottom: -26vw; }
.blob.b5 { --c: #3CB4D8; right: 4vw; bottom: -30vw; }
[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1160px; padding-top: 2.5rem; padding-bottom: 4rem; position: relative; z-index: 1; }

h1, h2, h3, h4, h5 { font-family: var(--display) !important; font-weight: 700 !important;
  letter-spacing: -0.02em; text-wrap: balance; color: var(--ink); }
[data-testid="stMetricValue"], .num { font-variant-numeric: tabular-nums; }
.hero code, .reveal code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: .92em;
  background: rgba(0,0,0,.05); border: 1px solid var(--hair); border-radius: 7px;
  padding: .05em .4em; color: var(--ink);
}

/* Hero */
.hero { text-align: center; padding: 2.2rem 0 1.6rem; }
.hero .pill {
  display: inline-flex; gap: .5rem; align-items: center; font-size: .82rem; color: var(--ink-2);
  background: rgba(255,255,255,.75); border: 1px solid var(--hair); border-radius: 999px;
  padding: .3rem .8rem; box-shadow: var(--drop); backdrop-filter: saturate(180%) blur(12px);
}
.hero .pill i { width: 7px; height: 7px; border-radius: 50%; background: var(--mint); display: inline-block; }
.hero h1 {
  font-family: var(--display) !important; font-weight: 500 !important; font-size: clamp(2.6rem, 7vw, 5.4rem);
  line-height: 1.0; letter-spacing: -0.045em; margin: 1.1rem 0 1rem; padding: 0; color: var(--ink);
}
.hero h1, .hero h1 span { color: var(--ink) !important; }
.hero h1 span span { color: #8A8A91 !important; }
.hero [data-testid="stHeaderActionElements"] { display: none; }
[data-testid="stTabs"] [role="tab"] > div:nth-child(2) { display: none !important; }
/* No heading anchor links, no theme switcher that would break the fixed palette */
[data-testid="stHeaderActionElements"], [data-testid="stMainMenu"] { display: none !important; }
.hero p { color: var(--ink-2); font-size: 1.15rem; line-height: 1.6; max-width: 640px; margin: 0 auto; }
.hero .stats { display: flex; justify-content: center; flex-wrap: wrap; gap: 2.4rem; margin-top: 1.8rem; }
.hero .stat b { display: block; font-family: var(--display); font-size: 1.7rem; font-weight: 700;
  color: var(--ink); font-variant-numeric: tabular-nums; letter-spacing: -0.02em; }
.hero .stat span { font-size: .82rem; color: var(--muted); }

/* Tabs as a segmented control */
[data-testid="stTabs"] [role="tablist"] {
  gap: .25rem; border: 1px solid var(--hair); background: rgba(255,255,255,.6);
  padding: .3rem; border-radius: 999px; width: fit-content; margin: 0 auto 1.4rem;
  backdrop-filter: saturate(180%) blur(12px);
}
[data-testid="stTabs"] [role="tab"] {
  padding: .5rem 1.25rem; border-radius: 999px; height: auto;
  transition: background-color .2s var(--ease), color .2s var(--ease);
}
[data-testid="stTabs"] [role="tab"] p { font-weight: 600; font-size: .98rem; color: var(--ink-2); }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] { background: var(--ink); }
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p { color: #F5F5F7; }
[data-testid="stTabs"] [role="tab"]:focus-visible { outline: 2px solid var(--brand); outline-offset: 2px; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"], [data-testid="stTabs"] [role="tablist"] + div:empty { display: none; }
[data-testid="stTabs"] [role="tab"], [data-testid="stTabs"] [role="tab"]::after, [data-testid="stTabs"] [role="tab"]::before { border-bottom: 0 !important; box-shadow: none !important; background-image: none; }
[data-testid="stTabs"] [role="tab"]::after { display: none !important; }

/* Cards */
[class*="st-key-card_"] {
  background: rgba(255,255,255,.94); border: 1px solid var(--hair) !important;
  border-radius: 22px !important; box-shadow: var(--drop);
  backdrop-filter: saturate(180%) blur(14px); padding: 1.1rem 1.2rem 1rem !important;
}
.st-key-result_panel {
  position: sticky; top: 1rem; background: rgba(255,255,255,.88); border-radius: 24px;
  padding: 1.4rem 1.4rem 1.1rem; border: 1px solid var(--hair); box-shadow: var(--drop);
  backdrop-filter: saturate(180%) blur(14px);
}

/* Buttons: pills */
.stButton button {
  border-radius: 999px; font-weight: 600; min-height: 2.9rem;
  transition: transform .15s var(--ease), box-shadow .2s var(--ease), background-color .2s var(--ease);
}
.stButton button[kind="primary"] { background: var(--ink); border-color: var(--ink); color: #F5F5F7; }
.stButton button[kind="primary"]:hover { background: #000; box-shadow: var(--drop-hover); }
.stButton button[kind="secondary"] { background: rgba(255,255,255,.85); border-color: var(--hair); }
.stButton button[kind="secondary"]:hover { border-color: var(--ink); color: var(--ink); }
.stButton button:active { transform: scale(.98); }
.st-key-predict button { min-height: 3.4rem; font-size: 1.05rem; }

.kpi {
  background: rgba(255,255,255,.85); border: 1px solid var(--hair); border-radius: 20px;
  padding: 1rem 1.15rem; box-shadow: var(--drop); height: 100%;
}
.kpi .label { font-size: .8rem; color: var(--muted); }
.kpi .value { font-family: var(--display); font-size: 1.9rem; font-weight: 700; color: var(--ink);
  font-variant-numeric: tabular-nums; letter-spacing: -0.02em; line-height: 1.2; }
.kpi .sub { font-size: .85rem; color: var(--muted); }

.placeholder {
  border: 1.5px dashed rgba(0,0,0,.18); border-radius: 18px; padding: 1.6rem 1.2rem; text-align: center;
  color: var(--muted); background: rgba(255,255,255,.6);
}
.placeholder .big { font-size: 2rem; }

@media (prefers-reduced-motion: no-preference) {
  .gauge-arc { animation: grow .8s var(--ease) both; }
  @keyframes grow { from { stroke-dashoffset: var(--full); } }
  .reveal { animation: rise .5s var(--ease) both; }
  @keyframes rise { from { opacity: 0; transform: translateY(8px); } }
}
@media (max-width: 640px) {
  .hero { padding-top: 1rem; }
  .hero .stats { gap: 1.2rem; }
  .st-key-result_panel { position: static; }
  .blob { width: 90vw; height: 90vw; }
}
/* Two stone guardians on the sides. At the top they stand apart; by the end of the
   page they step in and their raised hands reach over the edge of the content. */
[data-testid="stMain"] { scroll-timeline: --page block; }
.statues {
  position: fixed; inset: 0; z-index: -1; pointer-events: none;
  --edge: calc((100vw - 1160px) / 2 + 80px);   /* where the content starts */
  --hl: min(68vh, 760px);                        /* left statue height */
  --hr: calc(var(--hl) * 1.12);                  /* right one: same body height */
  --reach: 30px;                                 /* how far the hands cover content */
}
.statue { position: absolute; bottom: -2vh; margin: 0; filter: drop-shadow(0 30px 40px rgba(0,0,0,.18)); }
.statue img { height: 100%; width: auto; max-width: none !important; display: block; }
.statue { width: max-content; }
.statue.l { height: var(--hl); transform-origin: 30% 100%;
  left: calc(var(--edge) + 34px - var(--hl) * 0.768 * 0.78); }
.statue.r { height: var(--hr); transform-origin: 70% 100%;
  left: calc(100vw - var(--edge) - 34px - var(--hr) * 0.631 * 0.05); }
.statue figcaption {
  position: absolute; transform: translateX(-50%); white-space: nowrap; text-align: center;
  font: 700 11px/1.2 'Satoshi', 'Inter', sans-serif; letter-spacing: .3em; text-transform: uppercase;
  color: rgba(38,36,32,.88); mix-blend-mode: multiply;
  text-shadow: 0 1px 0 rgba(255,255,255,.45), 0 -1px 0 rgba(0,0,0,.35);
}
.statue.l figcaption { left: 42%; bottom: 8%; }
.statue.r figcaption { left: 38%; bottom: 14.5%; }
.statue.l { transform: translateX(-7vw) scale(.9); }
.statue.r { transform: translateX(7vw) scale(.9); }
/* Front layer: the same statues above the content, cut down to the raised hand */
/* soften the straight photo edges on the outer sides */
.statues:not(.front) .statue.l img { -webkit-mask-image: linear-gradient(to right, transparent, #000 14%); mask-image: linear-gradient(to right, transparent, #000 14%); }
.statues:not(.front) .statue.r img { -webkit-mask-image: linear-gradient(to left, transparent, #000 14%); mask-image: linear-gradient(to left, transparent, #000 14%); }
.statues.front { z-index: 5; }
.statues.front .statue { filter: none; }
.statues.front .statue.l { clip-path: ellipse(10% 8.5% at 78% 7.5%); }
.statues.front .statue.r { clip-path: ellipse(12% 9% at 13% 8.5%); }
@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: scroll()) {
    .statue.l { animation: near-l linear both; animation-timeline: --page; }
    .statue.r { animation: near-r linear both; animation-timeline: --page; }
    @keyframes near-l { from { transform: translateX(-7vw) scale(.9); opacity: .4; } to { transform: none; opacity: 1; } }
    @keyframes near-r { from { transform: translateX(7vw) scale(.9); opacity: .4; } to { transform: none; opacity: 1; } }
    /* hands layer fades in from nothing, so the overlap with the back layer never shows */
    .statues.front .statue.l { animation-name: near-lf; }
    .statues.front .statue.r { animation-name: near-rf; }
    @keyframes near-lf { from { transform: translateX(-7vw) scale(.9); opacity: 0; } 60% { opacity: 0; } to { transform: none; opacity: 1; } }
    @keyframes near-rf { from { transform: translateX(7vw) scale(.9); opacity: 0; } 60% { opacity: 0; } to { transform: none; opacity: 1; } }
  }
}
@media (max-width: 1200px) { .statues { display: none; } }
</style>
<div class="statues" aria-hidden="true">
  <figure class="statue l"><img src="app/static/statue_left.webp" alt=""><figcaption>Yerdauit Torekhan</figcaption></figure>
  <figure class="statue r"><img src="app/static/statue_right.webp" alt=""><figcaption>Khaled Mohamed</figcaption></figure>
</div>
<div class="statues front" aria-hidden="true">
  <figure class="statue l"><img src="app/static/statue_left.webp" alt=""></figure>
  <figure class="statue r"><img src="app/static/statue_right.webp" alt=""></figure>
</div>
<div class="blobs" aria-hidden="true">
  <div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div>
  <div class="blob b4"></div><div class="blob b5"></div>
</div>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def hero(metrics: dict, rows: int) -> None:
    stats = [
        (f"{rows:,}", "past marketing calls"),
        (f"{metrics['base_rate_yes']:.1%}", "said yes"),
        (f"{metrics['accuracy']:.1%}", "accuracy on test set"),
        (f"{metrics['roc_auc']:.2f}", "ROC-AUC"),
    ]
    stat_html = "".join(
        f'<div class="stat"><b>{escape(v)}</b><span>{escape(t)}</span></div>' for v, t in stats
    )
    st.markdown(
        '<div class="hero">'
        '<div class="pill"><i></i>Decision tree · Bank Marketing dataset</div>'
        "<h1>Term Deposit<br><span>Predictor.</span></h1>"
        "<p>Predicts whether a bank client will <code>subscribe</code> to a term deposit "
        "if the bank calls them, <code>before</code> the call is made.</p>"
        f'<div class="stats">{stat_html}</div>'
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
    r, c = 58, 74
    full = 2 * math.pi * r
    dash = full * prob
    angle = 2 * math.pi * base_rate - math.pi / 2
    tx1, ty1 = c + (r - 12) * math.cos(angle), c + (r - 12) * math.sin(angle)
    tx2, ty2 = c + (r + 12) * math.cos(angle), c + (r + 12) * math.sin(angle)
    return (
        f'<svg width="132" height="132" viewBox="0 0 148 148" role="img" '
        f'aria-label="Chance of subscribing {prob:.0%}, average client {base_rate:.1%}">'
        f'<circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="rgba(0,0,0,.07)" stroke-width="14"/>'
        f'<circle class="gauge-arc" cx="{c}" cy="{c}" r="{r}" fill="none" stroke="{color}" '
        f'stroke-width="14" stroke-linecap="round" stroke-dasharray="{dash:.1f} {full:.1f}" '
        f'style="--full:{dash:.1f}" transform="rotate(-90 {c} {c})"/>'
        f'<line x1="{tx1:.1f}" y1="{ty1:.1f}" x2="{tx2:.1f}" y2="{ty2:.1f}" '
        f'stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
        f'<text x="{c}" y="{c + 6}" text-anchor="middle" font-size="30" font-weight="700" '
        f'font-family="Satoshi, Inter, sans-serif" fill="{INK}" '
        f'style="font-variant-numeric:tabular-nums">{prob:.0%}</text>'
        f'<text x="{c}" y="{c + 25}" text-anchor="middle" font-size="11" fill="{MUTED}">'
        "chance</text></svg>"
    )
