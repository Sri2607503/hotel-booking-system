"""
app.py — Hotel Booking System
BIT1034 Advanced Programming Group Project

Main entry point. Initialises the DB and routes between pages via the sidebar.
"""

import streamlit as st
from database import init_db

st.set_page_config(
    page_title="Hotel Booking System",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS overrides ──────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Sidebar top brand area */
  [data-testid="stSidebar"] { background-color: #0F172A; }
  [data-testid="stSidebar"] hr { border-color: #334155; }

  /* Make dataframe index column invisible */
  [data-testid="stDataFrame"] th:first-child { display: none; }

  /* Tab styling */
  .stTabs [data-baseweb="tab-list"] { gap: 4px; }
  .stTabs [data-baseweb="tab"] {
      background: #1E293B;
      border-radius: 6px 6px 0 0;
      padding: 8px 18px;
      color: #94A3B8;
  }
  .stTabs [aria-selected="true"] {
      background: #334155 !important;
      color: #C9A84C !important;
      font-weight: 600;
  }

  /* Primary button gold */
  .stButton > button[kind="primary"] {
      background-color: #C9A84C !important;
      color: #0F172A !important;
      border: none;
      font-weight: 600;
  }
  .stButton > button[kind="primary"]:hover {
      background-color: #B8933C !important;
  }

  /* Metric cards */
  [data-testid="stMetric"] {
      background: #1E293B;
      border-radius: 8px;
      padding: 14px 16px;
  }

  /* Hide Streamlit branding */
  #MainMenu { visibility: hidden; }
  footer    { visibility: hidden; }
  header    { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Initialise database ───────────────────────────────────────────────────────
@st.cache_resource
def setup_database():
    init_db()
    return True

setup_database()

# ── Navigation ────────────────────────────────────────────────────────────────
PAGES = ["Dashboard", "Rooms", "Guests", "Bookings", "Reports"]

ICONS = {
    "Dashboard": "📊",
    "Rooms":     "🛏️",
    "Guests":    "👤",
    "Bookings":  "📋",
    "Reports":   "📈",
}

with st.sidebar:
    st.markdown("""
    <div style="padding:24px 16px 16px 16px; text-align:center;">
      <div style="font-size:2.2rem;">🏨</div>
      <div style="font-size:1.1rem;font-weight:700;color:#C9A84C;margin-top:4px;">
        Grand Hotel
      </div>
      <div style="font-size:0.75rem;color:#64748B;margin-top:2px;">
        Booking Management System
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    if "page" not in st.session_state:
        st.session_state["page"] = "Dashboard"

    for page_name in PAGES:
        label = f"{ICONS[page_name]}  {page_name}"
        is_active = st.session_state["page"] == page_name
        if st.button(
            label,
            key=f"nav_{page_name}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
        ):
            st.session_state["page"] = page_name
            st.rerun()

    st.markdown("---")
    st.caption("BIT1034 Advanced Programming")
    st.caption("Group Project — Hotel Booking System")

# ── Page routing ──────────────────────────────────────────────────────────────
current_page = st.session_state.get("page", "Dashboard")

if current_page == "Dashboard":
    from app_pages.dashboard import render
elif current_page == "Rooms":
    from app_pages.rooms import render
elif current_page == "Guests":
    from app_pages.guests import render
elif current_page == "Bookings":
    from app_pages.bookings import render
elif current_page == "Reports":
    from app_pages.reports import render
else:
    from app_pages.dashboard import render

render()
