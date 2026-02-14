import streamlit as st
import json
import os
import hashlib
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Groq Client
api_key = os.getenv("GROQ_API_KEY")
client = None
if api_key:
    try:
        client = Groq(api_key=api_key)
    except Exception as e:
        st.error(f"Error initializing Groq client: {e}")

# --- Configuration & Styling ---
st.set_page_config(
    page_title="StyleSense | AI Fashion",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Aesthetic Design (Dark Theme & High Contrast)
st.markdown("""
<style>
    /* Main Background and Text */
    .stApp {
        background-color: #0e1117; /* Very Dark Blue/Black */
        color: #fafafa; /* Bright White */
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    }
    
    /* Headings */
    h1, h2, h3 {
        color: #ffffff; /* Pure White */
        font-weight: 600; /* Bolder for contrast */
        letter-spacing: 0.5px;
    }

    h1 {
        border-bottom: 2px solid #FFD700; /* Gold underline */
        padding-bottom: 10px;
    }
    
    /* Buttons */
    .stButton>button {
        background-color: #FFD700; /* Gold */
        color: #000000; /* Black text */
        border-radius: 25px;
        border: 2px solid #FFD700;
        padding: 12px 28px;
        font-weight: 700;
        transition: all 0.3s ease;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stButton>button:hover {
        background-color: #000000;
        color: #FFD700;
        border: 2px solid #FFD700;
        transform: scale(1.05);
        box-shadow: 0 0 15px rgba(255, 215, 0, 0.4);
    }
    
    /* Input Fields */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea, .stSelectbox>div>div>div {
        background-color: #262730;
        border: 1px solid #4a4a4a;
        border-radius: 10px;
        color: #ffffff;
    }
    .stTextInput>div>div>input:focus {
        border-color: #FFD700;
        box-shadow: 0 0 5px rgba(255, 215, 0, 0.5);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #1a1c24;
        border-right: 1px solid #333;
    }
    
    /* Cards/Containers */
    .css-1r6slb0 {
        background-color: #1e1e1e;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    
    /* Custom Classes */
    .feature-card {
        background-color: #1e1e1e;
        padding: 25px;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.4);
        margin-bottom: 20px;
        border-left: 5px solid #FFD700;
        border: 1px solid #333;
    }
    .feature-card h3 {
        color: #FFD700 !important;
    }
    .welcome-text {
        font-size: 1.2rem;
        line-height: 1.6;
        color: #cccccc;
    }
    
    /* Success/Error/Warning */
    .stSuccess {
        background-color: rgba(0, 255, 0, 0.1);
        border-left: 5px solid #00ff00;
        color: #00ff00;
    }
    
</style>
""", unsafe_allow_html=True)

# --- User Management Logic ---
USER_DB_FILE = "users.json"

def load_users():
    if not os.path.exists(USER_DB_FILE):
        return {}
    try:
        with open(USER_DB_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_users(users):
    with open(USER_DB_FILE, "w") as f:
        json.dump(users, f)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_login(username, password):
    users = load_users()
    if username in users and users[username] == hash_password(password):
        return True
    return False

def register_user(username, password):
    users = load_users()
    if username in users:
        return False
    users[username] = hash_password(password)
    save_users(users)
    return True

# --- AI Generation Logic ---
def generate_content(prompt, model="llama-3.3-70b-versatile"):
    if not client:
        return "Error: Groq API Key not configured."
    
    try:
        completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are StyleSense AI, a sophisticated fashion consultant. "
                               "Your tone is chic, helpful, and trend-aware. "
                               "Provide concise, actionable, and stylish advice. "
                               "Format output with Markdown for readability."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            model=model,
            temperature=0.7,
            max_tokens=1024,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error generating content: {e}"

# --- Language Utils ---
TRANS = {
    "English": {"welcome": "Welcome to StyleSense", "subtitle": "Your Personal AI Fashion Consultant"},
    "Hindi": {"welcome": "StyleSense में आपका स्वागत है", "subtitle": "आपका व्यक्तिगत एआई फैशन सलाहकार"},
    "Spanish": {"welcome": "Bienvenido a StyleSense", "subtitle": "Tu Consultor de Moda Personal con IA"},
    "French": {"welcome": "Bienvenue chez StyleSense", "subtitle": "Votre Consultant Mode Personnel IA"}
}

# --- Main App ---
def main():
    if "user" not in st.session_state:
        st.session_state.user = None

    # Sidebar
    with st.sidebar:
        st.title("StyleSense ✨")
        
        # Language Selector
        lang = st.selectbox("Language / भाषा / Idioma / Langue", list(TRANS.keys()))
        st.session_state.lang = lang
        
        st.markdown("---")
        
        if st.session_state.user:
            st.success(f"Logged in as: {st.session_state.user}")
            if st.button("Logout"):
                st.session_state.user = None
                st.rerun()
            
            st.markdown("### Navigation")
            page = st.radio("Go to:", [
                "Home",
                "Social Media Content",
                "Emotion Outfit",
                "Weather Adapt",
                "Celebrity Match",
                "Culture Compass"
            ])
        else:
            page = "Auth"

    # Main Content Area
    if page == "Auth":
        st.header("Welcome / Swagat / Bienvenue")
        tab1, tab2 = st.tabs(["Login", "Sign Up"])
        
        with tab1:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Login")
                if submit:
                    if verify_login(username, password):
                        st.session_state.user = username
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")

        with tab2:
            with st.form("signup_form"):
                new_user = st.text_input("Choose Username")
                new_pass = st.text_input("Choose Password", type="password")
                submit_signup = st.form_submit_button("Sign Up")
                if submit_signup:
                    if new_user and new_pass:
                        if register_user(new_user, new_pass):
                            st.success("Account created! Please login.")
                        else:
                            st.error("Username already exists.")
                    else:
                        st.warning("Please fill all fields.")

    elif page == "Home":
        t = TRANS[st.session_state.lang]
        st.title(t["welcome"])
        st.markdown(f"*{t['subtitle']}*")
        
        st.markdown("""
        <div class="feature-card">
            <h3>✨ Elevate Your Style</h3>
            <p>Discover outfits that match your mood, weather, and unique personality using the power of Generative AI.</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### 🎭 Emotion Based")
            st.write("Outfits that match how you feel.")
            
            st.markdown("#### 🌤️ Weather Smart")
            st.write("Stay comfortable and chic, rain or shine.")
            
        with col2:
            st.markdown("#### 🌟 Celebrity Match")
            st.write("Find out which star shares your vibe.")
            
            st.markdown("#### 🌏 Culture Compass")
            st.write("Perfect looks for festivals and traditions.")

    elif page == "Social Media Content":
        st.header("📱 Social Media Style Content")
        st.caption("Generate viral-worthy fashion captions and posts.")
        
        topic = st.text_input("Enter Topic (e.g., Summer Vibes, Office Chic)")
        platform = st.selectbox("Select Platform", ["Instagram", "Twitter", "WhatsApp Status", "Blog Post"])
        
        if st.button("Generate Content ✨"):
            if topic:
                prompt = (f"Write a creative and engaging {platform} post about '{topic}' related to fashion. "
                          f"Language: {st.session_state.lang}. Use emojis and trending hashtags.")
                with st.spinner("Creating magic..."):
                    result = generate_content(prompt)
                    st.markdown(result)
            else:
                st.warning("Please enter a topic.")

    elif page == "Emotion Outfit":
        st.header("🎭 Emotion-based Recommendations")
        mood = st.selectbox("How are you feeling today?", 
                            ["Happy", "Confident", "Relaxed", "Energetic", "Melancholic", "Professional"])
        
        if st.button("Get Outfit ✨"):
            prompt = (f"Suggest a complete outfit for someone feeling '{mood}'. "
                      f"Explain why this outfit suits the mood. Language: {st.session_state.lang}.")
            with st.spinner("Analyzing mood..."):
                result = generate_content(prompt)
                st.markdown(result)

    elif page == "Weather Adapt":
        st.header("🌤️ Weather-Adaptive Styling")
        weather = st.text_input("Enter current weather (e.g., Rainy 20°C, Sunny 30°C)")
        occasion = st.text_input("What are you doing? (e.g., Work, Date, Hiking)")
        
        if st.button("Get Weather-Ready ✨"):
            if weather and occasion:
                prompt = (f"Suggest a stylish and practical outfit for '{weather}' weather for a '{occasion}'. "
                          f"Focus on fabric comfort and layering. Language: {st.session_state.lang}.")
                with st.spinner("Checking forecast style..."):
                    result = generate_content(prompt)
                    st.markdown(result)
            else:
                st.warning("Please fill details.")

    elif page == "Celebrity Match":
        st.header("🌟 Celebrity Style Matcher")
        uploaded_file = st.file_uploader("Upload your photo (simulated)", type=["jpg", "png"])
        user_desc = st.text_area("Or describe your personal style (Boho, Streetwear, Minimalist...)")
        
        if st.button("Find My Match ✨"):
            ctx = "Analyzing your style description..."
            if uploaded_file:
                ctx = "Analyzing image... (Simulated based on context provided)"
            
            prompt = (f"Based on this style description: '{user_desc}', identify a celebrity with a similar fashion sense "
                      f"and suggest 3 signature looks inspired by them. Language: {st.session_state.lang}.")
            
            with st.spinner(ctx):
                result = generate_content(prompt)
                st.markdown(result)

    elif page == "Culture Compass":
        st.header("🌏 Cultural & Festival Styling")
        event = st.text_input("Enter Festival or Event (e.g., Diwali, Coachella, Wedding)")
        region = st.text_input("Region/Tradition (Optional)")
        
        if st.button("Get Traditional Look ✨"):
            if event:
                prompt = (f"Suggest a traditional yet modern outfit for '{event}' related to '{region}' culture. "
                          f"Include accessories and styling tips. Language: {st.session_state.lang}.")
                with st.spinner("Consulting traditions..."):
                    result = generate_content(prompt)
                    st.markdown(result)
            else:
                st.warning("Please enter an event.")

if __name__ == "__main__":
    main()
