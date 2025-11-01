import streamlit as st
import json
from difflib import get_close_matches
import os
import time

# ------------------------------------------------------
# 🌿 PAGE CONFIGURATION
# ------------------------------------------------------
st.set_page_config(
    page_title="AI for Traditional Healing",
    page_icon="🌿",
    layout="centered"
)

# ------------------------------------------------------
# 🌿 CUSTOM GREEN THEME STYLES
# ------------------------------------------------------
st.markdown("""
    <style>
        .main {
            background-color: #eafbea;
            padding: 2rem;
        }
        .stButton>button {
            color: white;
            background-color: #2e8b57;
            border-radius: 10px;
            font-weight: bold;
        }
        .stTextInput>div>div>input {
            border: 1px solid #2e8b57;
            border-radius: 8px;
        }
        .stSelectbox>div>div>select {
            border: 1px solid #2e8b57;
            border-radius: 8px;
        }
        h1, h2, h3 {
            color: #0b6623;
        }
    </style>
""", unsafe_allow_html=True)

# ------------------------------------------------------
# 🌿 LOAD HERBAL DATA
# ------------------------------------------------------
def load_herbal_data():
    file_path = "herbs_data.json"
    if not os.path.exists(file_path):
        st.error("❌ herbs_data.json not found! Please make sure it’s in the same folder as app.py.")
        return {}
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

herbs_data = load_herbal_data()

# ------------------------------------------------------
# 🌿 USER SESSION MANAGEMENT
# ------------------------------------------------------
for key, default in {
    "page": "🏠 Home",
    "verified": False,
    "logged_in": False,
    "free_uses": 2,
    "verification_code": None
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ------------------------------------------------------
# 🌿 PAGE NAVIGATION
# ------------------------------------------------------
def navigate_to(page):
    st.session_state.page = page
    try:
        st.rerun()  # ✅ new Streamlit API
    except AttributeError:
        st.experimental_rerun()  # fallback for older versions

menu = st.sidebar.radio(
    "Navigation",
    ["🏠 Home", "🔐 Register/Login", "💳 Subscription", "🌿 AI Tool"],
    index=["🏠 Home", "🔐 Register/Login", "💳 Subscription", "🌿 AI Tool"].index(st.session_state.page)
)

st.session_state.page = menu

# ------------------------------------------------------
# 🏠 HOME PAGE
# ------------------------------------------------------
if st.session_state.page == "🏠 Home":
    st.title("🌿 Welcome to AI for Traditional Healing 🌿")
    st.write("""
        Discover the power of traditional herbal medicine guided by AI.
        \nThis tool helps you:
        - Identify possible illnesses from your symptoms  
        - Suggest herbal remedies and healing actions  
        - Translate herbs and advice into your preferred Kenyan language  
    """)
    st.info("Use the sidebar to **register, subscribe, or try the AI tool** after logging in.")
    st.write("---")
    st.caption("© 2025 AI for Traditional Healing | Built with love in Kenya 🇰🇪")

# ------------------------------------------------------
# 🔐 REGISTER / LOGIN SECTION
# ------------------------------------------------------
elif st.session_state.page == "🔐 Register/Login":
    st.header("User Login / Registration")
    action = st.selectbox("Select Action", ["Register", "Verify Account", "Login", "Forgot Password"])

    if action == "Register":
        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")

        if st.button("Register"):
            if name and email and password:
                st.session_state.verification_code = "4532"
                st.success(f"Welcome {name}! Verification code: {st.session_state.verification_code} (simulation)")
                st.info("Redirecting to verification page...")
                time.sleep(2)
                navigate_to("🔐 Register/Login")
                st.session_state.page_action = "Verify Account"
            else:
                st.warning("Please fill in all fields.")

    elif action == "Verify Account":
        code = st.text_input("Enter verification code")
        if st.button("Verify"):
            if code == st.session_state.verification_code:
                st.session_state.verified = True
                st.success("✅ Account verified successfully! Redirecting to login...")
                time.sleep(2)
                navigate_to("🔐 Register/Login")
            else:
                st.error("❌ Invalid verification code.")

    elif action == "Login":
        if not st.session_state.verified:
            st.warning("Please verify your account before login.")
        else:
            email = st.text_input("Email Address")
            password = st.text_input("Password", type="password")
            if st.button("Login"):
                st.session_state.logged_in = True
                st.success("✅ Login successful! You have 2 free AI uses remaining.")
                time.sleep(2)
                navigate_to("🌿 AI Tool")

    elif action == "Forgot Password":
        email = st.text_input("Enter your email to reset password")
        if st.button("Send Reset Link"):
            st.info("Password reset link sent (simulation).")

# ------------------------------------------------------
# 💳 SUBSCRIPTION SECTION
# ------------------------------------------------------
elif st.session_state.page == "💳 Subscription":
    st.header("Subscription Plans (Simulation in USD)")
    st.write("Choose your plan to continue using the AI tool after your 2 free tries.")
    plans = {
        "Daily": "$1",
        "Weekly": "$5",
        "Monthly": "$15",
        "Yearly": "$50"
    }

    for plan, price in plans.items():
        st.markdown(f"**{plan} Plan** — {price}")
        if st.button(f"Subscribe to {plan}", key=plan):
            st.success(f"You have subscribed to the {plan} plan (simulation).")
            st.session_state.free_uses = 999  # unlimited after subscription

# ------------------------------------------------------
# 🌿 AI TOOL SECTION
# ------------------------------------------------------
elif st.session_state.page == "🌿 AI Tool":
    st.header("AI Symptom Checker 🌿")

    if not st.session_state.logged_in:
        st.warning("⚠️ Please log in first.")
        if st.button("Go to Login"):
            navigate_to("🔐 Register/Login")

    else:
        st.write(f"Free uses remaining: {st.session_state.free_uses}")
        language = st.selectbox("Select Language", ["English", "Kiswahili", "Kalenjin", "Kikuyu", "Kisii", "Luo"])
        symptoms = st.text_area("Enter your symptoms (e.g., sore throat, headache, tiredness):")

        if st.button("Analyze Symptoms"):
            if not symptoms.strip():
                st.warning("Please enter your symptoms first.")
            elif st.session_state.free_uses <= 0:
                st.warning("Your free trials are over. Please subscribe to continue.")
                if st.button("Go to Subscription Page"):
                    navigate_to("💳 Subscription")
            else:
                st.session_state.free_uses -= 1
                symptoms_lower = symptoms.lower()
                best_match = None
                best_score = 0

                for illness, info in herbs_data.items():
                    for keyword in info["keywords"]:
                        matches = get_close_matches(keyword, [symptoms_lower], n=1, cutoff=0.5)
                        if matches:
                            score = len(matches[0]) / len(keyword)
                            if score > best_score:
                                best_score = score
                                best_match = illness

                if best_match:
                    data = herbs_data[best_match]
                    st.success(f"Possible Illness: {best_match}")
                    st.subheader("🌿 Recommended Herbs:")
                    herbs = data["herbs"].get(language, data["herbs"]["English"])
                    st.write(", ".join(herbs))
                    st.subheader("💧 Healing Actions:")
                    for act in data["actions"]:
                        st.write(f"- {act}")
                    st.info(f"⚕️ {data['safety']}")
                    st.caption(f"Translated in {language}.")
                else:
                    st.error("Sorry, I couldn’t identify your illness. Try describing more symptoms.")
