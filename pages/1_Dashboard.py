# pages/1_Dashboard.py
import streamlit as st
import pandas as pd
import numpy as np
import time # For potential redirect delay

# --- 1. Authentication Check ---
# This is the MOST IMPORTANT part of a protected page
if not st.session_state.get('authenticated', False):
    st.error("🚫 Access Denied! Please log in first.")
    # Optional: Add a small delay and redirect using st.switch_page (if available)
    # st.info("Redirecting to login page...")
    # time.sleep(2)
    # try:
    #     st.switch_page("app.py") # Navigate back to the main login page
    # except Exception:
        # Fallback if switch_page is not available or fails
    st.page_link("app.py", label="Go to Login Page", icon="🔒")
    st.stop() # Stop execution of this page

# --- If authenticated, proceed to render the dashboard ---

# --- Sidebar ---
st.sidebar.title(f"Welcome, {st.session_state.username}! 👋")
st.sidebar.success("You are authenticated.")
if st.sidebar.button("Logout"):
    # Clear all session state variables upon logout
    for key in st.session_state.keys():
        del st.session_state[key]
    st.sidebar.info("Logged out successfully.")
    # Redirect to login page after logout
    try:
        st.switch_page("app.py")
    except Exception:
        st.rerun() # Fallback

# --- Main Dashboard Content ---
st.title(f"📈 {st.session_state.username}'s Dashboard")
st.markdown("Welcome to your secure dashboard.")

# --- Display Session Token (for Demonstration) ---
st.subheader("Your Secure Session Details")
st.markdown(
    "This is your current session token (stored in `st.session_state`). "
    "In a real hijacking scenario, an attacker would need to obtain this "
    "(e.g., via XSS, network sniffing, unsecured storage) and inject it "
    "into their own browser session to try and impersonate you."
)
st.code(st.session_state.session_cookie, language="text")
st.warning("⚠️ **Demonstration Only:** Never expose real session tokens like this in a production application!")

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