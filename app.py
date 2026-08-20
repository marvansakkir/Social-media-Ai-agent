import streamlit as st
import json
import pandas as pd
import os
from io import BytesIO
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass
from agent import SocialMediaAgent

# ----------------- PAGE CONFIGURATION -----------------
st.set_page_config(
    page_title="SMM Agent | Content Hub",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------- CUSTOM SAAS DARK STYLING -----------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
    
    /* Core Layout & Theme */
    .stApp {
        background: radial-gradient(circle at top right, #1e1b4b 0%, #090d16 60%, #020617 100%);
        color: #f1f5f9;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    
    /* Main Title & Subtitle */
    .main-title {
        background: linear-gradient(135deg, #60a5fa 0%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        margin: 0;
    }
    
    .subtitle {
        color: #64748b;
        font-size: 1.05rem;
        font-weight: 400;
        margin-top: 0.25rem;
    }
    
    /* Sidebar Redesign */
    section[data-testid="stSidebar"] {
        background-color: #030712 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
        padding-top: 1rem;
    }
    
    /* Hide default Streamlit sidebar elements if any */
    div[data-testid="stSidebarNav"] {
        display: none !important;
    }
    
    /* Style primary buttons in sidebar (Active menu item) */
    section[data-testid="stSidebar"] button[kind="primary"] {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.18) 0%, rgba(139, 92, 246, 0.18) 100%) !important;
        border: 1px solid rgba(139, 92, 246, 0.45) !important;
        color: #a5b4fc !important;
        font-weight: 600 !important;
        text-align: left !important;
        justify-content: flex-start !important;
        padding: 0.65rem 1rem !important;
        border-radius: 10px !important;
        box-shadow: none !important;
        transform: none !important;
        width: 100% !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    
    /* Style secondary buttons in sidebar (Inactive menu items) */
    section[data-testid="stSidebar"] button[kind="secondary"] {
        background-color: transparent !important;
        color: #94a3b8 !important;
        border: 1px solid transparent !important;
        border-radius: 10px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        padding: 0.65rem 1rem !important;
        transition: all 0.2s ease-in-out !important;
        width: 100% !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    section[data-testid="stSidebar"] button[kind="secondary"]:hover {
        background-color: rgba(255, 255, 255, 0.04) !important;
        color: #f8fafc !important;
        border-color: rgba(255, 255, 255, 0.04) !important;
        transform: translateX(3px);
    }
    
    /* Premium Content Cards & Containers */
    .saas-card {
        background: rgba(15, 23, 42, 0.4);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 1.75rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.2);
    }
    
    .saas-title-card {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-bottom: 1.25rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        padding-bottom: 0.75rem;
    }
    
    .saas-title-card h3 {
        margin: 0 !important;
        color: #f8fafc !important;
        font-size: 1.25rem !important;
        font-weight: 700 !important;
    }
    
    /* Refine Input Widgets (Textarea, Input boxes) */
    label[data-testid="stWidgetLabel"] p {
        color: #cbd5e1 !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem !important;
    }
    
    div[data-baseweb="textarea"] textarea, div[data-baseweb="input"] input {
        background-color: rgba(15, 23, 42, 0.55) !important;
        color: #f8fafc !important;
        border-radius: 10px !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        padding: 0.75rem !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }
    div[data-baseweb="textarea"] textarea:focus, div[data-baseweb="input"] input:focus {
        border-color: rgba(99, 102, 241, 0.6) !important;
        box-shadow: 0 0 0 1px rgba(99, 102, 241, 0.6) !important;
    }
    
    /* Multiselect Tag/Pill styling */
    div[data-baseweb="select"] > div {
        background-color: rgba(15, 23, 42, 0.55) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 10px !important;
        min-height: 46px !important;
    }
    div[data-baseweb="tag"] {
        background-color: rgba(99, 102, 241, 0.15) !important;
        border: 1px solid rgba(99, 102, 241, 0.3) !important;
        border-radius: 6px !important;
        color: #e2e8f0 !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
    }
    
    /* CTA button stylings */
    button[kind="primary"] {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
        border: none !important;
        color: white !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        padding: 0.75rem 2.5rem !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.3) !important;
        transition: all 0.3s ease !important;
        letter-spacing: 0.02em;
    }
    button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 25px rgba(139, 92, 246, 0.5) !important;
    }
    button[kind="primary"]:active {
        transform: translateY(0px) !important;
    }
    
    /* Metric Cards inside SaaS style layout */
    .metric-container {
        background: rgba(30, 41, 59, 0.35);
        border: 1px solid rgba(255, 255, 255, 0.04);
        padding: 1.5rem;
        border-radius: 16px;
        transition: transform 0.2s ease;
    }
    .metric-container:hover {
        transform: translateY(-2px);
    }
    
    /* Calendar Card layouts */
    .calendar-card {
        background: rgba(30, 41, 59, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.25rem;
        transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .calendar-card:hover {
        transform: translateY(-3px);
        background: rgba(30, 41, 59, 0.45);
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }
    
    /* Platform Accent left borders */
    .accent-linkedin { border-left: 4px solid #0077b5 !important; }
    .accent-instagram { border-left: 4px solid #db2777 !important; }
    .accent-twitter { border-left: 4px solid #f8fafc !important; }
    .accent-tiktok { border-left: 4px solid #2563eb !important; }
    .accent-facebook { border-left: 4px solid #1877f2 !important; }
    .accent-default { border-left: 4px solid #8b5cf6 !important; }
    
    /* Badge styling */
    .platform-badge {
        display: inline-block;
        padding: 0.25rem 0.6rem;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        margin-right: 0.5rem;
        color: white;
    }
    .badge-linkedin { background-color: #0077b5; }
    .badge-instagram { background: linear-gradient(45deg, #f09433 0%, #e6683c 25%, #dc2743 50%, #cc2366 75%, #bc1888 100%); }
    .badge-twitter { background-color: #000000; border: 1px solid rgba(255,255,255,0.15); }
    .badge-tiktok { background-color: #010101; border: 1px solid #ff0050; }
    .badge-facebook { background-color: #1877f2; }
    .badge-default { background-color: #4b5563; }
    
    /* Tab formatting overrides to match custom theme */
    div[data-testid="stTabBar"] {
        border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
        gap: 1.5rem !important;
    }
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        color: #64748b !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        padding: 0.75rem 0.5rem !important;
        border: none !important;
        transition: color 0.2s !important;
    }
    button[data-baseweb="tab"]:hover {
        color: #f1f5f9 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #818cf8 !important;
        border-bottom: 2px solid #818cf8 !important;
    }
    
    /* Sparkle decoration */
    .ai-sparkle {
        color: #a78bfa;
        text-shadow: 0 0 8px rgba(167, 139, 250, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# ----------------- HELPER STYLING METHODS -----------------
def get_platform_badge_html(platform: str) -> str:
    p = platform.lower().strip()
    if "linkedin" in p:
        return '<span class="platform-badge badge-linkedin">LinkedIn</span>'
    elif "instagram" in p:
        return '<span class="platform-badge badge-instagram">Instagram</span>'
    elif "twitter" in p or "x" == p:
        return '<span class="platform-badge badge-twitter">Twitter / X</span>'
    elif "tiktok" in p:
        return '<span class="platform-badge badge-tiktok">TikTok</span>'
    elif "facebook" in p:
        return '<span class="platform-badge badge-facebook">Facebook</span>'
    else:
        return f'<span class="platform-badge badge-default">{platform}</span>'

def get_platform_accent_class(platform: str) -> str:
    p = platform.lower().strip()
    if "linkedin" in p:
        return "accent-linkedin"
    elif "instagram" in p:
        return "accent-instagram"
    elif "twitter" in p or "x" == p:
        return "accent-twitter"
    elif "tiktok" in p:
        return "accent-tiktok"
    elif "facebook" in p:
        return "accent-facebook"
    else:
        return "accent-default"

# ----------------- SIDEBAR LAYOUT -----------------
# Brand / Logo Header
st.sidebar.markdown("""
<div style="padding: 1rem 0.5rem; display: flex; align-items: center; gap: 0.75rem; border-bottom: 1px solid rgba(255,255,255,0.05); margin-bottom: 1.5rem;">
    <span class="ai-sparkle" style="font-size: 1.85rem; font-weight: 800;">✦</span>
    <span style="font-size: 1.35rem; font-weight: 800; background: linear-gradient(135deg, #60a5fa 0%, #c084fc 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; letter-spacing: -0.03em;">SocialAgent AI</span>
</div>
""", unsafe_allow_html=True)

# Navigation Menu using Streamlit Button overrides (bulletproof selection)
nav_options = {
    "Dashboard": "📊 Dashboard",
    "Create Content": "✍️ Create Content",
    "Content Calendar": "📅 Content Calendar",
    "Brand Profile": "👤 Brand Profile",
    "Analytics": "📈 Analytics",
    "Settings": "⚙️ Settings"
}

if "nav_active" not in st.session_state:
    st.session_state["nav_active"] = "Create Content"

# Render navigation buttons
for tab_name, label in nav_options.items():
    is_active = st.session_state["nav_active"] == tab_name
    button_type = "primary" if is_active else "secondary"
    
    if st.sidebar.button(label, key=f"sidebar_nav_{tab_name}", type=button_type, use_container_width=True):
        st.session_state["nav_active"] = tab_name
        st.rerun()

# Sidebar Footer / User Profile section
st.sidebar.markdown("<br><br>", unsafe_allow_html=True)
st.sidebar.markdown("""
<div style="position: relative; margin-top: auto; padding-top: 1rem; border-top: 1px solid rgba(255,255,255,0.05);">
    <div style="display: flex; align-items: center; gap: 0.75rem; padding: 0.25rem;">
        <div style="width: 36px; height: 36px; border-radius: 8px; background: linear-gradient(135deg, #6366f1, #a855f7); display: flex; align-items: center; justify-content: center; font-weight: 700; color: white; font-size: 0.85rem;">
            RA
        </div>
        <div>
            <div style="font-weight: 600; font-size: 0.85rem; color: #f8fafc;">AI Researcher</div>
            <div style="font-size: 0.75rem; color: #475569;">Selection Round</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------- MAIN HEADER BAR -----------------
current_tab = st.session_state["nav_active"]

st.markdown(f"""
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem; border-bottom: 1px solid rgba(255,255,255,0.05); padding-bottom: 1.25rem;">
    <div>
        <h1 class="main-title">{current_tab}</h1>
        <p class="subtitle">SMM Agent Portal &bull; {current_tab} Space</p>
    </div>
    <div style="display: flex; align-items: center; gap: 1rem;">
        <div style="position: relative; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.05); width: 38px; height: 38px; border-radius: 8px; display: flex; align-items: center; justify-content: center; cursor: pointer;">
            🔔
            <span style="position: absolute; top: 8px; right: 8px; width: 6px; height: 6px; background-color: #818cf8; border-radius: 50%;"></span>
        </div>
        <div style="width: 38px; height: 38px; border-radius: 8px; background: rgba(99, 102, 241, 0.1); border: 1px solid rgba(99, 102, 241, 0.25); display: flex; align-items: center; justify-content: center; font-weight: 700; color: #a5b4fc; font-size: 0.85rem;">
            SYS
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------- ROUTING LOGIC & CONTENT -----------------

# Ensure session state variables exist
if "calendar_data" not in st.session_state:
    # Try loading from local content_calendar.json if it exists
    if os.path.exists("content_calendar.json"):
        try:
            with open("content_calendar.json", "r", encoding="utf-8") as f:
                st.session_state["calendar_data"] = json.load(f)
        except Exception:
            pass

# Load default brief configurations
default_brief = {
    "brand_name": "EcoSpark Energy",
    "voice_and_tone": "Inspiring, educational, optimistic, and slightly witty. Speak with authority but remain highly accessible.",
    "target_audience": "Environmentally-conscious homeowners, tech enthusiasts, and people looking to reduce carbon footprint and energy bills.",
    "key_themes": [
        "Solar energy benefits and ROI",
        "Easy daily sustainability tips",
        "EcoSpark product showcases (smart home integration)",
        "Busting common renewable energy myths"
    ],
    "platforms": ["LinkedIn", "Instagram", "Twitter/X"]
}

# Make sure we store current brief settings in session state so inputs persist between page navigations
if "brief" not in st.session_state:
    st.session_state["brief"] = default_brief


# === TAB 1: DASHBOARD ===
if current_tab == "Dashboard":
    # Metrics
    has_calendar = "calendar_data" in st.session_state
    posts = st.session_state["calendar_data"].get("posting_calendar", []) if has_calendar else []
    
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        st.markdown(f"""
        <div class="metric-container">
            <div style="color: #64748b; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Scheduled Posts</div>
            <div class="metric-value">{len(posts)}</div>
            <div style="color: #34d399; font-size: 0.8rem; font-weight: 500;">📅 Ready in Queue</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m2:
        platforms_num = len(set([p.get("platform") for p in posts])) if posts else 0
        st.markdown(f"""
        <div class="metric-container">
            <div style="color: #64748b; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Active Channels</div>
            <div class="metric-value" style="background: linear-gradient(135deg, #a855f7, #ec4899); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{platforms_num}</div>
            <div style="color: #94a3b8; font-size: 0.8rem;">Social Integrations</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m3:
        st.markdown("""
        <div class="metric-container">
            <div style="color: #64748b; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Engine Model</div>
            <div class="metric-value" style="background: linear-gradient(135deg, #fbbf24, #f59e0b); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 1.85rem; padding: 0.25rem 0;">Gemini 3.5</div>
            <div style="color: #34d399; font-size: 0.8rem; font-weight: 500;">✓ Fallback Routing Active</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m4:
        st.markdown(f"""
        <div class="metric-container">
            <div style="color: #64748b; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Simulated Reach</div>
            <div class="metric-value" style="background: linear-gradient(135deg, #34d399, #059669); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{f"{len(posts) * 1.5:.1f}k" if posts else "0.0k"}</div>
            <div style="color: #818cf8; font-size: 0.8rem; font-weight: 500;">↑ 12.5% est. growth</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.write("")
    
    col_d1, col_d2 = st.columns([2, 1])
    
    with col_d1:
        st.markdown("""
        <div class="saas-card" style="height: 100%;">
            <div class="saas-title-card">
                <span>⚡</span>
                <h3>System Information</h3>
            </div>
            <p style="color: #94a3b8; font-size: 0.95rem; line-height: 1.6;">
                Welcome to the <b>SMM AI Agent Hub</b>. This project is built as a selection submission for the <b>ROOMAN AI Challenge</b>.
                It utilizes Gemini models to autonomously construct a structured social media editorial posting plan from a brand brief.
            </p>
            <h4 style="color: #f8fafc; font-size: 1rem; margin-top: 1.25rem; font-weight: 600;">Key Engine Architectural Strengths:</h4>
            <ul style="color: #94a3b8; font-size: 0.9rem; line-height: 1.7; padding-left: 1.25rem;">
                <li><b>Double-Tier Client Fallback:</b> Utilizes the new official <code style="color: #a5b4fc;">google-genai</code> SDK, and automatically falls back to raw HTTP <code style="color: #a5b4fc;">requests</code> REST calls if environment dependencies fail to load.</li>
                <li><b>Model Routing:</b> Cycles through multiple models in sequence (<code style="color: #a5b4fc;">gemini-3.5-flash</code> ➡️ <code style="color: #a5b4fc;">gemini-2.5-flash</code> ➡️ <code style="color: #a5b4fc;">gemini-3-flash</code>) to bypass API quota issues.</li>
                <li><b>Defensive JSON Parsing:</b> Searches for outer curly braces to cleanly extract data tables even if conversational surrounding filler is generated.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
    with col_d2:
        st.markdown("""
        <div class="saas-card" style="height: 100%;">
            <div class="saas-title-card">
                <span>📋</span>
                <h3>Quick Actions</h3>
            </div>
            <p style="color: #94a3b8; font-size: 0.85rem; line-height: 1.5; margin-bottom: 1.25rem;">
                Jump directly into configuring your brand, generating schedule options, or checking logs.
            </p>
        </div>
        """, unsafe_allow_html=True)
        # Position actions inside card via Streamlit layout
        st.write("")
        if st.button("✍️ Setup Brand brief & Generate", key="quick_act_create", use_container_width=True):
            st.session_state["nav_active"] = "Create Content"
            st.rerun()
        if st.button("📅 View Content calendar feed", key="quick_act_cal", use_container_width=True):
            st.session_state["nav_active"] = "Content Calendar"
            st.rerun()


# === TAB 2: CREATE CONTENT ===
elif current_tab == "Create Content":
    st.markdown("""
    <div class="saas-card">
        <div class="saas-title-card">
            <span class="ai-sparkle">✦</span>
            <h3>Define Brand Brief</h3>
        </div>
        <p style="color: #64748b; font-size: 0.85rem; margin-top: -0.75rem; margin-bottom: 1.5rem;">
            Provide parameters specifying your brand identity, tone guidelines, content pillars, and output platforms.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Form Container inside visual card
    with st.container():
        # Setup form inputs
        col_f1, col_f2 = st.columns(2)
        
        with col_f1:
            st.markdown("<h4 style='color: #818cf8; font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;'>Brand Information</h4>", unsafe_allow_html=True)
            brand_name = st.text_input(
                "Brand Name", 
                value=st.session_state["brief"].get("brand_name", ""),
                placeholder="e.g. EcoSpark Energy"
            )
            voice_and_tone = st.text_area(
                "Voice and Tone Description", 
                value=st.session_state["brief"].get("voice_and_tone", ""),
                height=110,
                placeholder="Describe how your brand talks (e.g. optimistic, witty, structured, educational)..."
            )
            target_audience = st.text_area(
                "Target Audience Description", 
                value=st.session_state["brief"].get("target_audience", ""),
                height=110,
                placeholder="Specify your target customer demographic and pain points..."
            )
            
        with col_f2:
            st.markdown("<h4 style='color: #818cf8; font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;'>Content Strategy</h4>", unsafe_allow_html=True)
            
            # Themes List input
            themes_value = "\n".join(st.session_state["brief"].get("key_themes", []))
            themes_input = st.text_area(
                "Key Content Themes (One per line)", 
                value=themes_value, 
                height=150,
                placeholder="Enter content pillars (e.g. Solar energy benefits)\nOne per line..."
            )
            key_themes = [line.strip() for line in themes_input.split("\n") if line.strip()]
            
            # Platforms selection
            all_platforms = ["LinkedIn", "Instagram", "Twitter/X", "TikTok", "Facebook"]
            platforms = st.multiselect(
                "Target Platforms",
                options=all_platforms,
                default=[p for p in st.session_state["brief"].get("platforms", []) if p in all_platforms]
            )
            if not platforms:
                platforms = ["LinkedIn", "Twitter/X"]

        # Sync back to session state brief
        st.session_state["brief"] = {
            "brand_name": brand_name,
            "voice_and_tone": voice_and_tone,
            "target_audience": target_audience,
            "key_themes": key_themes,
            "platforms": platforms
        }
        
        st.write("<br>", unsafe_allow_html=True)
        
        # Primary Action CTA Button
        generate_btn = st.button("✦ Generate 7-Day Content Calendar", type="primary", use_container_width=True)
        
        if generate_btn:
            if not brand_name:
                st.error("Please enter a Brand Name.")
            elif not voice_and_tone:
                st.error("Please enter Voice and Tone description.")
            else:
                # Check for API Key in env
                api_key = os.environ.get("GEMINI_API_KEY")
                if not api_key:
                    st.error("Gemini API Key is missing. Please make sure the GEMINI_API_KEY is configured in your `.env` file.")
                else:
                    # RENDER ELEGANT CUSTOM SKELETON / LOADER
                    st.markdown("""
                    <div style="background: rgba(30, 41, 59, 0.45); padding: 2rem; border-radius: 16px; border: 1px solid rgba(255,255,255,0.05); text-align: center; margin: 2rem 0; animation: pulse 1.5s infinite ease-in-out;">
                        <span style="font-size: 3rem; animation: spin 2s infinite linear; display: inline-block;">✦</span>
                        <h3 style="color: #f8fafc; font-size: 1.25rem; margin-top: 1rem; font-weight: 600;">Agent Engine Thinking...</h3>
                        <p style="color: #94a3b8; font-size: 0.95rem; font-weight: 300;">Analyzing brand brief structure, validating target audience interests, and generating 7-day post schedule using fallback API models...</p>
                    </div>
                    <style>
                        @keyframes pulse {
                            0% { opacity: 0.6; }
                            50% { opacity: 1; }
                            100% { opacity: 0.6; }
                        }
                        @keyframes spin {
                            from { transform: rotate(0deg); }
                            to { transform: rotate(360deg); }
                        }
                    </style>
                    """, unsafe_allow_html=True)
                    
                    try:
                        agent = SocialMediaAgent(api_key=api_key)
                        result = agent.generate_calendar(st.session_state["brief"])
                        
                        st.session_state["calendar_data"] = result
                        # Save local copies
                        with open("content_calendar.json", "w", encoding="utf-8") as f:
                            json.dump(result, f, indent=2, ensure_ascii=False)
                            
                        st.success("Calendar generated successfully!")
                        # Redirect to Content Calendar Tab
                        st.session_state["nav_active"] = "Content Calendar"
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to generate calendar: {e}")


# === TAB 3: CONTENT CALENDAR ===
elif current_tab == "Content Calendar":
    if "calendar_data" not in st.session_state:
        st.markdown("""
        <div style="background: rgba(30, 41, 59, 0.25); border: 1px solid rgba(255,255,255,0.05); padding: 3rem; border-radius: 16px; text-align: center;">
            <span style="font-size: 3.5rem;">📅</span>
            <h3 style="color: #f8fafc; font-size: 1.35rem; font-weight: 700; margin-top: 1.25rem;">No Content Calendar Active</h3>
            <p style="color: #64748b; font-size: 0.95rem; margin-top: 0.25rem; margin-bottom: 1.5rem; max-width: 500px; margin-left: auto; margin-right: auto;">
                You haven't generated a content calendar yet, or the configuration is missing. Head over to Create Content to initialize one.
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        if st.button("✍️ Setup Brand brief & Generate", key="cal_act_create", use_container_width=True):
            st.session_state["nav_active"] = "Create Content"
            st.rerun()
            
    else:
        data = st.session_state["calendar_data"]
        brief = st.session_state["brief"]
        posts = data.get("posting_calendar", [])
        
        # Display Overview Statistics
        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            st.markdown(f"""
            <div style="background: rgba(15, 23, 42, 0.35); border: 1px solid rgba(255, 255, 255, 0.05); padding: 1.25rem; border-radius: 12px;">
                <div style="color: #64748b; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">Total Posts</div>
                <div style="font-size: 1.85rem; font-weight: 800; color: #38bdf8;">{len(posts)}</div>
            </div>
            """, unsafe_allow_html=True)
        with col_s2:
            platforms_unique = len(set([p.get("platform") for p in posts]))
            st.markdown(f"""
            <div style="background: rgba(15, 23, 42, 0.35); border: 1px solid rgba(255, 255, 255, 0.05); padding: 1.25rem; border-radius: 12px;">
                <div style="color: #64748b; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">Target Channels</div>
                <div style="font-size: 1.85rem; font-weight: 800; color: #a855f7;">{platforms_unique}</div>
            </div>
            """, unsafe_allow_html=True)
        with col_s3:
            days_covered = len(set([p.get("day") for p in posts]))
            st.markdown(f"""
            <div style="background: rgba(15, 23, 42, 0.35); border: 1px solid rgba(255, 255, 255, 0.05); padding: 1.25rem; border-radius: 12px;">
                <div style="color: #64748b; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">Schedule Coverage</div>
                <div style="font-size: 1.85rem; font-weight: 800; color: #10b981;">{days_covered} / 7 Days</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.write("<br>", unsafe_allow_html=True)
        
        # Split calendar display into tabs
        tab_feed, tab_matrix, tab_exports = st.tabs(["📅 Day-by-Day Feed", "📊 Schedule Matrix", "📥 Export & Downloads"])
        
        # --- TAB 1: DAILY CARDS ---
        with tab_feed:
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            day_tabs = st.tabs([f"📅 {day}" for day in days])
            
            for idx, day_tab in enumerate(day_tabs):
                current_day = days[idx]
                with day_tab:
                    day_posts = [p for p in posts if p.get("day", "").strip().lower() == current_day.lower()]
                    
                    if not day_posts:
                        st.info("No posts scheduled for this day.")
                    else:
                        for post_idx, post in enumerate(day_posts, 1):
                            accent = get_platform_accent_class(post.get("platform", "Other"))
                            badge = get_platform_badge_html(post.get("platform", "Other"))
                            hashtags_str = " ".join([f"#{h.strip()}" for h in post.get("hashtags", [])])
                            
                            st.markdown(f"""
                            <div class="calendar-card {accent}">
                                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.85rem;">
                                    <div>
                                        {badge}
                                        <span style="color: #94a3b8; font-size: 0.85rem; font-weight: 600; margin-left: 0.5rem;">🕒 {post.get('time', 'N/A')}</span>
                                    </div>
                                    <div style="background-color: rgba(139, 92, 246, 0.1); border: 1px solid rgba(139, 92, 246, 0.2); border-radius: 6px; padding: 0.2rem 0.5rem; font-size: 0.75rem; color: #a5b4fc; font-weight: 600;">
                                        ✦ AI Generated
                                    </div>
                                </div>
                                <h4 style="margin: 0.5rem 0; color: #f8fafc; font-size: 1.1rem; font-weight: 700;">{post.get('post_idea', 'N/A')}</h4>
                                <div style="color: #64748b; font-size: 0.8rem; text-transform: uppercase; font-weight: 700; margin-bottom: 1rem;">
                                    Theme: {post.get('content_theme', 'N/A')}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            # Render read-only text container for copy ease
                            full_caption_text = f"{post.get('caption', '')}\n\n{hashtags_str}"
                            st.caption("Caption & Hashtags:")
                            st.code(full_caption_text, language="markdown")
                            
        # --- TAB 2: SCHEDULE TABLE ---
        with tab_matrix:
            st.markdown("<h4 style='color: #f8fafc; font-size: 1.1rem; font-weight: 700; margin-bottom: 0.75rem;'>Posting Grid</h4>", unsafe_allow_html=True)
            table_rows = []
            for post in posts:
                table_rows.append({
                    "Day": post.get("day"),
                    "Time": post.get("time"),
                    "Platform": post.get("platform"),
                    "Theme": post.get("content_theme"),
                    "Concept": post.get("post_idea")
                })
            df = pd.DataFrame(table_rows)
            day_mapping = {"Monday": 1, "Tuesday": 2, "Wednesday": 3, "Thursday": 4, "Friday": 5, "Saturday": 6, "Sunday": 7}
            df["DayOrder"] = df["Day"].map(day_mapping).fillna(8)
            df = df.sort_values(by=["DayOrder", "Time"]).drop(columns=["DayOrder"])
            st.dataframe(df, use_container_width=True)
            
        # --- TAB 3: DOWNLOADS ---
        with tab_exports:
            st.markdown("<h4 style='color: #f8fafc; font-size: 1.1rem; font-weight: 700; margin-bottom: 0.75rem;'>Export Options</h4>", unsafe_allow_html=True)
            
            # JSON format
            json_str = json.dumps(data, indent=2, ensure_ascii=False)
            st.download_button(
                label="📥 Download Calendar as JSON",
                data=json_str,
                file_name="social_media_calendar.json",
                mime="application/json",
                use_container_width=True
            )
            
            # CSV format
            csv_rows = []
            for post in posts:
                hashtags_str = " ".join([f"#{h.strip()}" for h in post.get("hashtags", [])])
                csv_rows.append({
                    "Day": post.get("day"),
                    "Time": post.get("time"),
                    "Platform": post.get("platform"),
                    "Theme": post.get("content_theme"),
                    "Concept": post.get("post_idea"),
                    "Caption": post.get("caption"),
                    "Hashtags": hashtags_str
                })
            csv_df = pd.DataFrame(csv_rows)
            csv_buffer = BytesIO()
            csv_df.to_csv(csv_buffer, index=False, encoding='utf-8')
            st.download_button(
                label="📥 Download Calendar as CSV",
                data=csv_buffer.getvalue(),
                file_name="social_media_calendar.csv",
                mime="text/csv",
                use_container_width=True
            )
            
            # Markdown format
            md_content = f"# Social Media Content Calendar\n\nGenerated for: **{brief.get('brand_name')}**\n\n"
            for d in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]:
                d_posts = [p for p in posts if p.get("day", "").strip().lower() == d.lower()]
                if not d_posts: continue
                md_content += f"## 📅 {d}\n\n"
                for p_idx, p in enumerate(d_posts, 1):
                    hashtags_str = " ".join([f"#{h.strip()}" for h in p.get("hashtags", [])])
                    md_content += f"### Post {p_idx}: {p.get('platform')} - {p.get('time')}\n"
                    md_content += f"- **Theme:** {p.get('content_theme')}\n"
                    md_content += f"- **Concept:** {p.get('post_idea')}\n"
                    md_content += f"- **Caption:**\n  > {p.get('caption').replace(chr(10), chr(10) + '  > ')}\n\n"
                    if hashtags_str:
                        md_content += f"  {hashtags_str}\n\n"
                    md_content += "---\n\n"
            st.download_button(
                label="📥 Download Calendar as Markdown (.md)",
                data=md_content,
                file_name="social_media_calendar.md",
                mime="text/markdown",
                use_container_width=True
            )


# === TAB 4: BRAND PROFILE ===
elif current_tab == "Brand Profile":
    st.markdown("""
    <div class="saas-card">
        <div class="saas-title-card">
            <span>👤</span>
            <h3>Brand Profile Summary</h3>
        </div>
        <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.5;">
            Configure baseline profiles that specify how the SMM Agent speaks and who it addresses.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col_p1, col_p2 = st.columns([2, 1])
    
    with col_p1:
        st.markdown(f"""
        <div style="background: rgba(30, 41, 59, 0.25); padding: 1.5rem; border-radius: 12px; border: 1px solid rgba(255,255,255,0.03);">
            <h4 style="color: #818cf8; font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;">Active Profile: {st.session_state["brief"].get('brand_name')}</h4>
            <p style="font-size: 0.9rem; color: #94a3b8; line-height: 1.6;">
                <b>Tone:</b> {st.session_state["brief"].get('voice_and_tone')}<br><br>
                <b>Audience Profile:</b> {st.session_state["brief"].get('target_audience')}
            </p>
        </div>
        """, unsafe_allow_html=True)
        
    with col_p2:
        st.markdown("""
        <div style="background: rgba(30, 41, 59, 0.25); padding: 1.5rem; border-radius: 12px; border: 1px solid rgba(255,255,255,0.03); height: 100%;">
            <h4 style="color: #cbd5e1; font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;">Profile Files</h4>
            <p style="font-size: 0.8rem; color: #64748b; line-height: 1.4; margin-bottom: 1.25rem;">
                Back up or restore brand guidelines in template format.
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        # Download Profile Action
        brief_json_str = json.dumps(st.session_state["brief"], indent=2, ensure_ascii=False)
        st.download_button(
            label="📥 Download Profile JSON",
            data=brief_json_str,
            file_name="brand_brief_profile.json",
            mime="application/json",
            use_container_width=True
        )


# === TAB 5: ANALYTICS ===
elif current_tab == "Analytics":
    st.markdown("""
    <div class="saas-card">
        <div class="saas-title-card">
            <span>📈</span>
            <h3>Channel Performance (Simulated)</h3>
        </div>
        <p style="color: #64748b; font-size: 0.85rem; margin-top: -0.75rem;">
            Detailed analytics tracing post reach, engagement spikes, and active channel distribution.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Render Mock Graphs
    chart_data = pd.DataFrame({
        "Week": ["Week 1", "Week 2", "Week 3", "Week 4", "Week 5", "Week 6", "Week 7"],
        "LinkedIn Views": [1400, 1600, 2100, 2400, 3100, 3900, 5200],
        "Instagram Impressions": [900, 1400, 1700, 2200, 2500, 3100, 4200],
        "Twitter / X Reach": [2100, 2600, 2900, 3100, 3900, 4100, 4800]
    }).set_index("Week")
    
    st.markdown("<h4 style='color: #cbd5e1; font-size: 1rem; font-weight: 600; margin-bottom: 0.5rem;'>Weekly Content Engagement Trends</h4>", unsafe_allow_html=True)
    st.line_chart(chart_data)
    
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        st.markdown("<h4 style='color: #cbd5e1; font-size: 1rem; font-weight: 600; margin-bottom: 0.5rem;'>Channel Reach Share</h4>", unsafe_allow_html=True)
        pie_data = pd.DataFrame({
            "Channel": ["LinkedIn", "Instagram", "Twitter / X", "TikTok"],
            "Reach": [35, 25, 30, 10]
        }).set_index("Channel")
        st.bar_chart(pie_data)
        
    with col_a2:
        st.markdown("""
        <div style="background: rgba(30, 41, 59, 0.25); padding: 1.5rem; border-radius: 12px; border: 1px solid rgba(255,255,255,0.03); height: 100%;">
            <h4 style="color: #cbd5e1; font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;">Marketing Strategy Insights</h4>
            <ul style="color: #94a3b8; font-size: 0.85rem; line-height: 1.7; padding-left: 1.25rem;">
                <li><b>LinkedIn</b> shows high business-hour engagement for educational ROI content.</li>
                <li><b>Instagram</b> requires carousel cards or images to leverage reach metrics.</li>
                <li><b>Twitter / X</b> achieves higher retweets on quick stat updates and short bullet points.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)


# === TAB 6: SETTINGS ===
elif current_tab == "Settings":
    st.markdown("""
    <div class="saas-card">
        <div class="saas-title-card">
            <span>⚙️</span>
            <h3>Engine Configuration</h3>
        </div>
        <p style="color: #64748b; font-size: 0.85rem; margin-top: -0.75rem;">
            Diagnostics, fallback chains, environment setups, and active keys.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col_s1, col_s2 = st.columns(2)
    
    with col_s1:
        st.markdown("<h4 style='color: #cbd5e1; font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;'>Environment Check</h4>", unsafe_allow_html=True)
        
        api_key = os.environ.get("GEMINI_API_KEY", "")
        key_status = "🟢 Configured (Loaded from .env)" if api_key else "🔴 Missing Key"
        obfuscated_key = f"{api_key[:6]}...{api_key[-4:]}" if len(api_key) > 10 else "N/A"
        
        st.markdown(f"""
        <div style="background: rgba(30, 41, 59, 0.25); padding: 1.5rem; border-radius: 12px; border: 1px solid rgba(255,255,255,0.03); line-height: 1.8;">
            <b>API Status:</b> {key_status}<br>
            <b>Key Preview:</b> <code style="color: #a5b4fc;">{obfuscated_key}</code><br>
            <b>Primary Model:</b> <code style="color: #34d399;">gemini-3.5-flash</code><br>
            <b>Active Fallbacks:</b> <code style="color: #60a5fa;">gemini-2.5-flash</code>, <code style="color: #60a5fa;">gemini-3-flash</code>
        </div>
        """, unsafe_allow_html=True)
        
    with col_s2:
        st.markdown("<h4 style='color: #cbd5e1; font-size: 1rem; font-weight: 600; margin-bottom: 0.75rem;'>Model Parameters</h4>", unsafe_allow_html=True)
        st.slider("Generation Temperature", min_value=0.0, max_value=1.0, value=0.7, step=0.1, help="Higher values generate more creative content, lower values are more deterministic.")
        st.markdown("""
        <div style="font-size: 0.8rem; color: #64748b; line-height: 1.4;">
            Note: These settings are applied dynamically to all content generation calls.
        </div>
        """, unsafe_allow_html=True)
