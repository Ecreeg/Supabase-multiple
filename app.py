import streamlit as st
from supabase import create_client
import requests

# -------------------- APP CONFIG --------------------
st.set_page_config(page_title="Cross-Culture Humor Mapper", page_icon="🌍", layout="centered")

# -------------------- SECRETS --------------------
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
OPENROUTER_API_KEY = st.secrets["OPENROUTER_API_KEY"]

# -------------------- FUNCTIONS --------------------
def get_supabase_client():
    """Create a new Supabase client for each user session."""
    return create_client(SUPABASE_URL, SUPABASE_KEY)

def signup(email, password):
    """Register a new user."""
    try:
        client = get_supabase_client()
        client.auth.sign_up({"email": email, "password": password})
        st.success("✅ Account created! Please log in now.")
    except Exception as e:
        st.error(f"❌ Signup failed: {e}")

def login(email, password):
    """Authenticate a user."""
    try:
        client = get_supabase_client()
        user_session = client.auth.sign_in_with_password({"email": email, "password": password})
        if user_session and user_session.user:
            st.session_state["logged_in"] = True
            st.session_state["user_email"] = email
            st.session_state["supabase_client"] = client
            st.toast(f"Welcome, {email}! 🎉", icon="✅")
        else:
            st.error("Invalid credentials.")
    except Exception as e:
        st.error(f"❌ Login failed: {e}")

def logout():
    """Logout the current user."""
    if "supabase_client" in st.session_state:
        try:
            st.session_state["supabase_client"].auth.sign_out()
        except Exception:
            pass
    st.session_state.clear()
    st.info("👋 Logged out successfully!")
    st.stop()

def translate_humor(input_text, target_culture):
    """Use OpenRouter/Mistral to culturally adapt the humor."""
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": "https://openrouter.ai",
        "X-Title": "Cross-Culture Humor Mapper"
    }

    prompt = (
        f"Translate or adapt the following joke or phrase into humor suitable for {target_culture} culture. "
        f"Maintain the spirit of the joke but make it funny and understandable to that culture.\n\n"
        f"Input: {input_text}\n\nTranslated Humor:"
    )

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json={
                "model": "mistralai/mistral-small-3.1",
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=20
        )

        data = response.json()
        if "choices" in data:
            return data["choices"][0]["message"]["content"]
        return "❌ No response received from humor model."
    except Exception as e:
        return f"⚠️ Translation error: {e}"

# -------------------- UI --------------------
st.title("🌍 Cross-Culture Humor Mapper")
st.markdown("**Translate humor between cultures with AI-powered fun! 😄**")

# -------------------- AUTH SECTION --------------------
if "logged_in" not in st.session_state:
    tab_login, tab_signup = st.tabs(["🔑 Login", "🆕 Signup"])

    with tab_login:
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login", use_container_width=True):
            login(email, password)

    with tab_signup:
        email = st.text_input("Email", key="signup_email")
        password = st.text_input("Password", type="password", key="signup_password")
        if st.button("Sign Up", use_container_width=True):
            signup(email, password)

else:
    st.success(f"✅ Logged in as {st.session_state['user_email']}")
    if st.button("Logout", type="primary"):
        logout()

    st.divider()
    st.subheader("🎭 Humor Translator")

    input_text = st.text_area("Enter a joke or funny phrase:", placeholder="Type something like 'Why did the chicken cross the road?'")
    target_culture = st.text_input("Target culture:", placeholder="e.g., Japanese, Indian, German")

    if st.button("Translate Humor 🎉", use_container_width=True):
        if not input_text or not target_culture:
            st.warning("Please fill in both fields.")
        else:
            with st.spinner("Translating your humor... 🤖💬"):
                result = translate_humor(input_text, target_culture)
                st.success("✅ Culturally adapted humor:")
                st.markdown(f"### {result}")
