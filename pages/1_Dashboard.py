# pages/1_Dashboard.py
import streamlit as st
import pandas as pd
import numpy as np
import time

# --- MODIFIED Authentication Check ---
# WARNING: This check is INSECURE for demonstration ONLY.
# It only checks if the custom cookie *exists* in the current session state,
# not if the user actually authenticated properly.
# It DOES NOT allow hijacking from a different browser session.

# Check if 'session_cookie' exists AND is not None/empty in the current session state
if not st.session_state.get('session_cookie'): # Check if the key exists and has a truthy value
    st.error("🚫 Access Denied! Session cookie not found in current session state.")
    st.info("This indicates you haven't successfully logged in *in this specific browser session*.")
    st.page_link("app.py", label="Go to Login Page", icon="🔒")
    st.stop() # Stop execution of this page

# --- If session_cookie exists, proceed (INSECURE) ---

# --- Sidebar ---
st.sidebar.title(f"Welcome, {st.session_state.get('username', 'User')}! 👋") # Use .get for safety
st.sidebar.warning("Auth Check Modified (Insecure Demo)")
if st.sidebar.button("Logout"):
    # Clear all session state variables upon logout
    for key in list(st.session_state.keys()): # Iterate over a copy of keys
        del st.session_state[key]
    st.sidebar.info("Logged out successfully.")
    # Redirect to login page after logout
    try:
        st.switch_page("app.py")
    except Exception:
        st.rerun() # Fallback

# --- Main Dashboard Content ---
st.title(f"📈 {st.session_state.get('username', 'User')}'s Dashboard")
st.markdown("Welcome to your secure dashboard.")

# --- Display Session Token (for Demonstration) ---
st.subheader("Your Secure Session Details")
st.markdown(
    "This is your current session token (stored in `st.session_state`). "
    "With the modified (insecure) check, the dashboard only verifies if this value *exists* in the current session state."
)
st.code(st.session_state.session_cookie, language="text")
st.warning("⚠️ **Demonstration Only:** Never expose real session tokens or rely solely on their existence for authentication!")

# --- Sample Data Visualization ---
st.subheader("Sample Data Visualization")
chart_data = pd.DataFrame(
    np.random.randn(20, 3),
    columns=['Sales', 'Operations', 'Finance']
)
st.area_chart(chart_data)

col1, col2 = st.columns(2)
with col1:
    st.dataframe(chart_data.head())
with col2:
    st.metric(label="Revenue (YTD)", value="$ 1.2M", delta="12%")