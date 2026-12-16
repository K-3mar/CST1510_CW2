"""
ui.py - Week 11: the look shared by every page.

The colours live in .streamlit/config.toml. This file holds the little that a
theme cannot do: a few style touches and the bar with the user menu.
"""

import streamlit as st

from app_model.session import log_out

CSS = """
.block-container { max-width: 1200px; }

/* tabs: the chosen tab becomes a soft pill */
[data-testid="stTab"] { border-radius: 999px; padding: 0.3rem 1rem; transition: background 0.3s ease; }
[data-testid="stTab"][aria-selected="true"] { background: rgba(232, 162, 74, 0.2); }
[data-testid="stTab"] > div:last-child:not([data-testid]) { display: none; }
[role="tablist"] { border-bottom: none !important; gap: 0.25rem; }

/* the user menu sits in the top bar, to the left of Deploy and the page menu */
.st-key-usermenu { position: fixed; top: 0.45rem; right: 8rem; width: auto; z-index: 1000000; }
.st-key-usermenu button { min-height: 2.2rem; padding: 0.2rem 1rem; }

/* cards fade in, buttons lift a little, the user menu grows from its corner */
[data-testid="stMetric"] { animation: reveal 0.8s ease-out; }
@keyframes reveal { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
.stButton > button, .stDownloadButton > button { transition: transform 0.15s ease; }
.stButton > button:hover, .stDownloadButton > button:hover { transform: translateY(-1px); }
[data-testid="stPopoverBody"] > * { transform-origin: top right; animation: grow 0.18s ease-out; }
@keyframes grow { from { opacity: 0; transform: scale(0.92); } to { opacity: 1; transform: scale(1); } }
"""


def style_page():
    """Add the style touches. Called once from main.py."""
    st.html(f"<style>{CSS}</style>")


def show_header():
    """The user menu, pinned in the top bar next to the page menu. Nothing to show when logged out."""
    if not st.session_state["logged_in"]:
        return
    with st.container(key="usermenu"):
        with st.popover(f"👤 {st.session_state['username']}"):
            st.caption(f"Role: {st.session_state['role']}")
            if st.button("Log out", width="stretch", key="header_logout"):
                log_out()
                st.rerun()
