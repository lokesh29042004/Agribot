import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
from pathlib import Path

# Add local imports path
sys.path.append(str(Path(__file__).parent))

# Try importing bot modules
try:
    from agricultural_advisor_bot import AgriculturalAdvisorBot
    from weather_service import WeatherService
    from improved_policy_chatbot import ImprovedPolicyChatbot
except ImportError as e:
    st.error(f"Error importing modules: {e}")
    st.info("Please ensure all required files are in the same directory")

# Page configuration
st.set_page_config(page_title="Agricultural Advisor Bot", layout="wide")

# ---------- Custom CSS Styling ----------
st.markdown("""
<style>
    html, body, [class*="css"] {
        height: 100%;
        margin: 0;
        padding: 0;
        overflow: hidden;
    }

    .stApp {
        background: url('https://www.agora-agriculture.org/fileadmin/Sections/Home/AGRAR_Website_Verlauf_20240924_Landinpage-Header_1920x1080.jpg') no-repeat center center fixed;
        background-size: cover;
        display: flex;
        flex-direction: column;
        height: 100vh;
    }

    .navbar {
        background: white;
        padding: 1rem 2rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        z-index: 1001;
        height: 60px;
    }

  .chat-container {
    position: fixed;
    top: 70px;
    bottom: 100px;  /* ensures input bar space */
    left: 0;
    right: 0;
    overflow-y: auto;
    padding: 1.5rem 2rem;
}


  .input-area {
    position: fixed !important;
    bottom: 0 !important;
    left: 0 !important;
    right: 0 !important;
    width: 100% !important;
    background: white !important;
    padding: 1rem 2rem !important;
    box-shadow: 0 -2px 8px rgba(0,0,0,0.1) !important;
    z-index: 9999 !important;
    transform: none !important;
    margin: 0 !important;
  }
  
  .input-area * {
    position: relative !important;
  }
  
  .stApp > div:last-child {
    position: fixed !important;
    bottom: 0 !important;
    left: 0 !important;
    right: 0 !important;
    z-index: 9999 !important;
  }

    .stTextArea textarea {
        min-height: 56px !important;
        max-height: 300px !important;
        resize: vertical !important;
        border-radius: 10px !important;
        
    }

    .message {
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 10px;
        max-width: 80%;
        word-wrap: break-word;
    }

    .user-message {
        background: #e5e7eb;
        margin-left: auto;
    }

    .bot-message {
        background: white;
        border: 1px solid #e5e7eb;
    }

    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.5rem 1.5rem;
        font-weight: bold;
    }

    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 15px;
        font-size: 0.875rem;
        font-weight: bold;
    }

    .status-online { background: #d4edda; color: #155724; }
    .status-offline { background: #f8d7da; color: #721c24; }

</style>
""", unsafe_allow_html=True)

# ---------- Session Initialization ----------
if "bot" not in st.session_state:
    st.session_state.bot = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "show_examples" not in st.session_state:
    st.session_state.show_examples = True
if "show_about" not in st.session_state:
    st.session_state.show_about = False

# ---------- Helper Functions ----------
def initialize_bot():
    """Initialize the agricultural advisor bot."""
    try:
        if st.session_state.bot is None:
            bot = AgriculturalAdvisorBot()
            bot.user_city = "Kanpur"
            bot.user_crop = "Wheat"
            bot.user_language = "English"
            bot.is_initialized = True
            st.session_state.bot = bot
        return True
    except Exception as e:
        st.error(f"Error initializing bot: {e}")
        return False


def process_query_with_fallback(query: str) -> str:
    """Process query safely and fill missing setup values."""
    try:
        if not st.session_state.bot:
            return "Bot not initialized. Please start the bot first."

        response = st.session_state.bot.process_query(query)

        if "Setup Required" in response or "complete the initial setup" in response:
            query_lower = query.lower()
            cities = ["mumbai", "delhi", "kanpur", "lucknow", "pune", "indore"]
            crops = ["wheat", "rice", "maize", "sugarcane", "cotton"]
            for city in cities:
                if city in query_lower:
                    st.session_state.bot.user_city = city.title()
            for crop in crops:
                if crop in query_lower:
                    st.session_state.bot.user_crop = crop.title()
            st.session_state.bot.is_initialized = True
            response = st.session_state.bot.process_query(query)
        return response
    except Exception as e:
        return f"Error processing query: {str(e)}"


# ---------- Navigation Bar ----------
st.markdown("""
<div class="navbar">
    <div class="navbar-brand">🌾 AGRIBOT</div>
    <div class="navbar-nav">
        <span class="nav-link">About Bot</span>
    </div>
</div>
""", unsafe_allow_html=True)

if st.button("About Bot", key="about_toggle"):
    st.session_state.show_about = not st.session_state.show_about

# ---------- Chat Display ----------
st.markdown('<div class="chat-container" id="chat-box">', unsafe_allow_html=True)

if st.session_state.chat_history:
    for msg in st.session_state.chat_history:
        role_class = "user-message" if msg["role"] == "user" else "bot-message"
        st.markdown(f"""
        <div class="message {role_class}">
            <strong>{'You' if msg['role']=='user' else 'Bot'} ({msg['timestamp']}):</strong><br>
            {msg['content']}
        </div>
        """, unsafe_allow_html=True)
else:
    if not st.session_state.bot:
        st.info("⚠️ Please start the bot first!")
    elif st.session_state.show_examples:
        st.markdown("""
        <div class="message bot-message">
            <strong>Bot:</strong><br>
            👋 Welcome! Here are some examples of what you can ask me:<br><br>
            • गेहूं का भाव क्या है?<br>
            • Weather in Kanpur<br>
            • PM Kisan Yojana details<br>
            • Rice farming tips<br>
            • Mandi prices today
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("👋 Start the conversation below!")

st.markdown('</div>', unsafe_allow_html=True)

# ---------- Status ----------
col1, col2 = st.columns([3, 1])
with col1:
    st.subheader("Chat with Agricultural Advisor")
with col2:
    if st.session_state.bot:
        st.markdown('<span class="status-badge status-online">Online</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status-badge status-offline">Offline</span>', unsafe_allow_html=True)
        if st.button("Start Bot"):
            if initialize_bot():
                st.session_state.show_examples = True
                st.success("Bot started successfully!")
                st.rerun()

# ---------- Input Section (Fixed at Bottom) ----------
st.markdown('<div class="input-area" style="position: fixed !important; bottom: 0 !important; left: 0 !important; right: 0 !important; z-index: 9999 !important; background: white !important;">', unsafe_allow_html=True)

col1, col2, col3 = st.columns([6, 1, 1])

with col1:
    user_input = st.text_area(
        "Ask me anything about agriculture:",
        placeholder="Type your question here...",
        height=56,
        max_chars=500,
        label_visibility="collapsed"
    )

with col2:
    if st.button("Send", use_container_width=True):
        if not st.session_state.bot:
            st.error("Please start the bot first!")
        elif user_input.strip():
            if st.session_state.show_examples:
                st.session_state.show_examples = False
            st.session_state.chat_history.append({
                "role": "user",
                "content": user_input,
                "timestamp": datetime.now().strftime("%H:%M")
            })
            with st.spinner("Processing your question..."):
                response = process_query_with_fallback(user_input)
                st.session_state.chat_history.append({
                    "role": "bot",
                    "content": response,
                    "timestamp": datetime.now().strftime("%H:%M")
                })
            st.rerun()

with col3:
    if st.button("Clear", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.show_examples = True
        st.rerun()

st.markdown('</div>', unsafe_allow_html=True)

# ---------- Load custom JavaScript ----------
with open('layout.js', 'r') as f:
    js_code = f.read()

st.components.v1.html(f"""
<script>
{js_code}
</script>
""", height=0)
