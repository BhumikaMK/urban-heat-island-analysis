"""Shared styling for every page."""

import streamlit as st

CSS = """
<style>
.stApp { background: linear-gradient(180deg, #121c33 0%, #0e1525 45%); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] { background: #0b1120; border-right: 1px solid #2a3757; }
.brand { font-size: 1.25rem; font-weight: 700; }
.brand span { display: block; font-size: .85rem; font-weight: 400; color: #9fb0cf; }
.hero {
    padding: 3rem 2.5rem; border: 1px solid #2a3757; border-radius: 1rem;
    background:
        radial-gradient(circle at 85% 30%, rgba(242,140,56,.35), transparent 40%),
        radial-gradient(circle at 65% 90%, rgba(46,196,166,.28), transparent 45%),
        repeating-radial-gradient(circle at 85% 30%, transparent 0 34px,
                                  rgba(255,255,255,.05) 35px 36px),
        #111b31;
}
.hero h1 { margin: 0; padding: 0; font-size: clamp(2rem, 4.5vw, 3.2rem); }
.hero h2 { margin: .4rem 0; padding: 0; font-size: 1.15rem; color: #2ec4a6; }
.hero p { max-width: 38rem; margin: .8rem 0 0; color: #c3cde3; }
[data-testid="stMetric"] {
    background: #17213a; border: 1px solid #2a3757; border-radius: .8rem;
    padding: 1rem 1.2rem; transition: border-color .2s, transform .2s;
}
[data-testid="stMetric"]:hover { border-color: #f28c38; transform: translateY(-2px); }
.cards { display: grid; gap: 1rem; margin-bottom: 1rem;
         grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); }
.card { background: #17213a; border: 1px solid #2a3757; border-radius: .8rem;
        border-left: 4px solid #2ec4a6; padding: 1rem 1.2rem;
        transition: transform .2s; }
.card:hover { transform: translateY(-2px); }
.card small { display: block; color: #9fb0cf; }
.card b { display: block; font-size: 1.3rem; margin: .2rem 0; }
.card.High { border-left-color: #ff5a4f; }
.card.Medium { border-left-color: #f28c38; }
@media (max-width: 900px) { .hero { padding: 1.8rem 1.2rem; } }
[data-testid="stMetricValue"] { font-size: 1.5rem; }
[data-testid="stMetric"] { padding: .8rem; }
[data-testid="stMetricDelta"] { font-size: .7rem; }
</style>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)