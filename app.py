# app.py (Login Page)
import streamlit as st
import pandas as pd
import pickle
import os
import uuid
import hashlib

# Attempt to get the session ID - Keep this for potential future use
try:
    from streamlit.runtime.scriptrunner import get_script_run_ctx
except ImportError:
    from streamlit.report_thread import get_report_ctx as get_script_run_ctx

# --- 1. Page Config ---
# Must be the first Streamlit command
st.set_page_config(
    page_title="Secure Login",
    page_icon="🔒",
    layout="centered"
)

# --- 2. Initialize Session State ---
# Ensures these keys exist across page navigations
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'username' not in st.session_state:
    st.session_state.username = None
if 'session_cookie' not in st.session_state:
    st.session_state.session_cookie = None

# --- 3. Security & Model Functions ---

def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

@st.cache_resource
def load_anomaly_model():
    model_path = os.path.join('model', 'rf_pipeline_model.pkl')
    if not os.path.exists(model_path):
        st.error(f"Model file not found at {model_path}.")
        st.error("Run `optimized_training_script.py` first.")
        return None
    try:
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        return model
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None

def get_user_metadata(simulated_user_type):
    # Examples match the training data features
    if simulated_user_type == "Normal User (NY)":
        metadata = {
            "request_type": "GET",
            "status_code": 200,
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.93 Safari/537.36",
            "location": "New York"
        }
    elif simulated_user_type == "Normal User (London)":
        metadata = {
            "request_type": "GET",
            "status_code": 200,
            "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Safari/605.1.15",
            "location": "London"
        }
    elif simulated_user_type == "Anomalous Bot (404)": # Suspicious
        metadata = {
            "request_type": "GET",
            "status_code": 404,
            "user_agent": "SuspiciousBot/1.0 (Scraping)",
            "location": "Moscow"
        }
    else: # "Anomalous POST" - Suspicious
        metadata = {
            "request_type": "POST",
            "status_code": 200,
            "user_agent": "python-requests/2.25.1",
            "location": "New York"
        }
    return metadata

def check_for_anomaly(model, metadata_dict):
    if model is None: return False
    data = pd.DataFrame([metadata_dict])
    try:
        prediction = model.predict(data)
        is_anomalous = (prediction[0] == 1) # Model predicts 1 for anomalous
        return is_anomalous
    except Exception as e:
        st.warning(f"Error during anomaly prediction: {e}")
        return False # Fail safe

# --- 4. Main Login Logic ---

def show_login_page(model):
    st.title("🔒 Secure Login")

    # --- Developer Controls ---
    st.sidebar.title("🧪 Developer Controls")
    st.sidebar.info("Test the model using known patterns.")
    simulated_user_type = st.sidebar.selectbox(
        "Simulate User Type",
        ("Normal User (NY)", "Normal User (London)", "Anomalous Bot (404)", "Anomalous POST"),
        key="user_type_sim" # Unique key for the selectbox
    )
    st.sidebar.markdown("---")

    # --- Login Form ---
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

        if submitted:
            # --- DEMO CREDENTIALS ---
            demo_users = {
                "admin": hash_password("password123"),
                "user": hash_password("streamlit")
            }

            # 1. Collect Metadata *before* checking credentials
            metadata = get_user_metadata(simulated_user_type)

            with st.spinner("Analyzing login attempt..."):
                st.write(f"_(Checking... {metadata['user_agent'][:30]}... from {metadata['location']})_")
                # 2. Run Anomaly Detection
                is_anomalous = check_for_anomaly(model, metadata)

            if is_anomalous:
                # 3. ANOMALY DETECTED: Deny Access
                st.error(
                    "**Access Denied: Suspicious Activity Detected.**\n\n"
                    "Your login attempt was flagged by our security model. "
                    "Access is blocked."
                )
                # Ensure authentication state is false
                st.session_state.authenticated = False
                st.session_state.username = None
                st.session_state.session_cookie = None
            else:
                # 4. NO ANOMALY: Proceed to check credentials
                if username in demo_users and \
                   demo_users[username] == hash_password(password):
                    # 5. SUCCESS: Grant Access
                    st.success("Login Successful!")
                    # Set session state variables
                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.session_state.session_cookie = str(uuid.uuid4()) # Generate session token

                    # **IMPORTANT: Use st.switch_page() for navigation**
                    # Requires Streamlit 1.28 or later
                    # pip install --upgrade streamlit
                    try:
                       st.switch_page("pages/1_Dashboard.py")
                    except Exception as e:
                       st.error("Navigation failed. Ensure you are using Streamlit 1.28+.")
                       st.error(f"Error details: {e}")
                       # Fallback for older versions (less smooth)
                       st.info("Redirecting... Please wait.")
                       st.page_link("pages/1_Dashboard.py", label="Go to Dashboard manually if redirect fails.")
                       # A simple rerun might sometimes work, but switch_page is preferred
                       # st.rerun() 

                else:
                    # 6. FAILED LOGIN: Invalid Credentials
                    st.error("Invalid username or password.")
                    st.session_state.authenticated = False
                    st.session_state.username = None
                    st.session_state.session_cookie = None

    st.markdown("---")
    st.info(
        "**Demo Credentials:**\n"
        "- **User:** `admin`, **Pass:** `password123`\n"
        "- **User:** `user`, **Pass:** `streamlit`"
    )

# --- Main App Execution ---
model = load_anomaly_model()

# If already authenticated, maybe redirect to dashboard immediately?
# Optional: uncomment if you want logged-in users to skip login page
# if st.session_state.authenticated:
#     try:
#         st.switch_page("pages/1_Dashboard.py")
#     except Exception:
#         st.info("Already logged in. Navigating to dashboard...")
#         st.page_link("pages/1_Dashboard.py", label="Go to Dashboard")


if model is not None:
    # Only show login if not authenticated
    if not st.session_state.authenticated:
        show_login_page(model)
    else:
        # If authenticated but somehow on the login page, offer link to dashboard
        st.success(f"Welcome back, {st.session_state.username}! You are already logged in.")
        st.page_link("pages/1_Dashboard.py", label="Go to Dashboard", icon="📈")

else:
    st.error("Application cannot start: Model failed to load.")