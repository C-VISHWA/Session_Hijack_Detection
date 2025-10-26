# Secure Streamlit Auth App with Anomaly Detection

This project demonstrates a secure, multi-page Streamlit application with a login system integrated with a pre-authentication anomaly detection model built with `scikit-learn`.

The model is trained on `realistic_session_data.csv` to identify suspicious login patterns based on request type, status code, user agent, and location.

## Features

-   **Multi-Page Structure:**
    -   `app.py`: Handles the secure login process.
    -   `pages/1_Dashboard.py`: A protected dashboard page.
-   **Secure Login (`app.py`):**
    -   Password Hashing (`hashlib`).
    -   Session Management (`st.session_state`).
    -   **Pre-Authentication Anomaly Detection:** Loads the trained `Pipeline` model (`rf_pipeline_model.pkl`). Checks user metadata (User-Agent, Location, etc.) *before* verifying the password. If flagged as suspicious, login is blocked, preventing session token generation.
-   **Protected Dashboard (`pages/1_Dashboard.py`):**
    -   Checks for a valid authentication flag (`st.session_state.authenticated`) upon loading.
    -   Redirects unauthenticated users back to the login page.
    -   Displays the session token for demonstration purposes.

## Session Hijacking Demonstration

This application is structured to help demonstrate session hijacking concepts **and its detection/prevention**:

1.  **Normal Login:** Log in successfully as a "Normal User" (e.g., `admin`/`password123`). The anomaly detector allows this, `st.session_state.authenticated` is set to `True`, and a session token is generated and displayed on the dashboard.
2.  **"Stealing" the Token:** Copy the session token displayed on the dashboard.
3.  **Simulating Hijacking:**
    * Open a new incognito browser window or a different browser entirely (to simulate a different user/attacker).
    * Try navigating directly to the dashboard URL (e.g., `http://localhost:8501/Dashboard`). You will be blocked and redirected to login because `st.session_state.authenticated` is `False` in this new session.
    * **This app does not provide a mechanism to inject the stolen token.** In a real attack, the attacker would use browser developer tools (Application -> Cookies/Session Storage) or other methods to manually insert the stolen session identifier. Streamlit's session management is primarily server-side, making simple cookie injection less effective than in traditional web apps, but the *principle* is what we demonstrate.
4.  **Demonstrating Prevention:**
    * Now, on the login page (`app.py`) of the *attacker's* browser, select an **"Anomalous"** user type in the sidebar (e.g., "Anomalous Bot (404)").
    * Enter the *correct* credentials (`admin`/`password123`).
    * Click "Login".
    * **The anomaly detector flags the login attempt itself as suspicious and blocks it.** The attacker is prevented from getting a valid authenticated session, even with correct credentials, because their *behavioral metadata* was anomalous.

**Key Takeaway:** While session tokens *can* be stolen, robust security includes detecting suspicious behavior *during the authentication process* to prevent attackers from establishing legitimate sessions in the first place.

## Local Setup

1.  **Clone or Download:** Get all files into a local folder.
2.  **Create & Activate Virtual Environment:**
    ```bash
    python -m venv venv
    # Windows: .\venv\Scripts\activate
    # macOS/Linux: source venv/bin/activate
    ```
3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
4.  **Train Your Model:**
    Run this once to create `model/rf_pipeline_model.pkl`.
    ```bash
    python optimized_training_script.py
    ```
5.  **Run the App:**
    ```bash
    streamlit run app.py
    ```

## How to Use

1.  **Run the app:** `streamlit run app.py`.
2.  **Login:** Use credentials like `admin`/`password123` or `user`/`streamlit`. Use the sidebar to simulate different user types to test the anomaly detection.
3.  **Access Dashboard:** Successful, non-anomalous logins will redirect you to the Dashboard page.
4.  **Logout:** Use the logout button in the dashboard sidebar.