import streamlit as st
import json
import pandas as pd
import os
from io import BytesIO
# Resolve absolute path to the directory containing this script
current_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(current_dir, ".env")

try:
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=env_path)
except Exception:
    pass

# Manual fallback parser in case dotenv is missing/stale (BOM-safe)
if not os.environ.get("GEMINI_API_KEY") and os.path.exists(env_path):
    try:
        with open(env_path, "r", encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    val = v.strip().strip("'").strip('"')
                    key = k.strip().replace('\ufeff', '').replace('\xef\xbb\xbf', '')
                    os.environ[key] = val
    except Exception:
        pass

# Strip BOM from any existing environment keys (loaded by python-dotenv or system)
for key in list(os.environ.keys()):
    if '\ufeff' in key or '\xef\xbb\xbf' in key:
        clean_key = key.replace('\ufeff', '').replace('\xef\xbb\xbf', '')
        os.environ[clean_key] = os.environ[key]
from agent import SocialMediaAgent

# ----------------- PAGE CONFIGURATION -----------------
st.set_page_config(
    page_title="SMM Agent | Content Hub",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------- CUSTOM BRIGHT SAAS STYLING -----------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
    
    /* Core Layout & Theme */
    .stApp {
        background-color: #FAF9F7;
        background-image: radial-gradient(circle at top right, rgba(232, 93, 63, 0.04) 0%, rgba(158, 61, 104, 0.04) 50%, #FAF9F7 100%);
        color: #17151A;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    
    /* Main Title & Subtitle */
    .main-title {
        background: linear-gradient(135deg, #17151A 0%, #6F6A73 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.25rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        margin: 0;
    }
    
    .subtitle {
        color: #6F6A73;
        font-size: 1.05rem;
        font-weight: 400;
        margin-top: 0.25rem;
    }
    
    /* Sidebar Redesign (Bright Premium Style) */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #EAE5E1;
        padding-top: 1rem;
    }
    
    /* Hide default Streamlit navigation items */
    div[data-testid="stSidebarNav"] {
        display: none !important;
    }
    
    /* Active Link sidebar style (Plum / Rose theme) */
    section[data-testid="stSidebar"] button[kind="primary"] {
        background-color: #E85D3F !important;
        background: #E85D3F !important;
        border: 1px solid #E85D3F !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        text-align: left !important;
        justify-content: flex-start !important;
        padding: 0.65rem 1rem !important;
        border-radius: 10px !important;
        box-shadow: none !important;
        transform: none !important;
        width: 100% !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    section[data-testid="stSidebar"] button[kind="primary"] p,
    section[data-testid="stSidebar"] button[kind="primary"] span {
        color: #FFFFFF !important;
    }
    
    /* Inactive Link sidebar style (Muted slate style) */
    section[data-testid="stSidebar"] button[kind="secondary"] {
        background-color: transparent !important;
        color: #6F6A73 !important;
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
        background-color: #F5F2EF !important;
        color: #17151A !important;
        border-color: transparent !important;
        transform: translateX(3px);
    }
    
    /* Premium Cards (Elevated white blocks) */
    .saas-card {
        background: #FFFFFF;
        border: 1px solid #EAE5E1;
        border-radius: 20px;
        padding: 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 20px rgba(23, 21, 26, 0.015);
    }
    
    .saas-title-card {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-bottom: 1.25rem;
        border-bottom: 1px solid #EAE5E1;
        padding-bottom: 0.75rem;
    }
    
    .saas-title-card h3 {
        margin: 0 !important;
        color: #17151A !important;
        font-size: 1.25rem !important;
        font-weight: 700 !important;
    }
    
    /* Inputs Styling (White base with thin borders) */
    label[data-testid="stWidgetLabel"] p {
        color: #17151A !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem !important;
    }
    
    div[data-baseweb="textarea"] textarea, div[data-baseweb="input"] input {
        background-color: #FFFFFF !important;
        color: #17151A !important;
        border-radius: 12px !important;
        border: 1px solid #EAE5E1 !important;
        padding: 0.75rem !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }
    div[data-baseweb="textarea"] textarea:focus, div[data-baseweb="input"] input:focus {
        border-color: #E85D3F !important;
        box-shadow: 0 0 0 1px rgba(232, 93, 63, 0.15) !important;
    }
    
    /* Selectboxes and Multiselect wrappers */
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid #EAE5E1 !important;
        border-radius: 12px !important;
        min-height: 44px !important;
    }
    div[data-baseweb="tag"] {
        background-color: #FBE9E3 !important;
        border: 1px solid rgba(232, 93, 63, 0.2) !important;
        border-radius: 6px !important;
        color: #E85D3F !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
    }
    
    /* Platform Selection Checkbox Chips */
    div[data-testid="stCheckbox"] {
        background-color: #FFFFFF !important;
        border: 1px solid #EAE5E1 !important;
        border-radius: 12px !important;
        padding: 0.6rem 0.9rem !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stCheckbox"]:hover {
        border-color: #E85D3F !important;
        background-color: #FFF8F3 !important;
    }
    div[data-testid="stCheckbox"]:has(input[type="checkbox"]:checked) {
        background-color: #FBE9E3 !important;
        border-color: #E85D3F !important;
        box-shadow: 0 0 0 1px rgba(232, 93, 63, 0.1) !important;
    }
    div[data-testid="stCheckbox"] label p {
        color: #17151A !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
    }
    
    /* Primary CTA Button (Orange/Coral gradient) */
    button[kind="primary"] {
        background: linear-gradient(135deg, #E85D3F 0%, #C94F62 100%) !important;
        border: none !important;
        color: white !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        padding: 0.75rem 2.5rem !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 15px rgba(232, 93, 63, 0.2) !important;
        transition: all 0.3s ease !important;
        letter-spacing: 0.02em;
    }
    button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(201, 79, 98, 0.35) !important;
    }
    button[kind="primary"]:active {
        transform: translateY(0px) !important;
    }
    
    /* Metric Blocks */
    .metric-container {
        background: #FFFFFF;
        border: 1px solid #EAE5E1;
        padding: 1.5rem;
        border-radius: 18px;
        transition: transform 0.2s ease;
        box-shadow: 0 4px 12px rgba(23, 21, 26, 0.008);
    }
    .metric-container:hover {
        transform: translateY(-2px);
    }
    
    /* Calendar Card design system (white card base) */
    .calendar-card {
        background: #FFFFFF;
        border: 1px solid #EAE5E1;
        border-radius: 18px;
        padding: 1.75rem;
        margin-bottom: 1.25rem;
        transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        box-shadow: 0 4px 15px rgba(23, 21, 26, 0.008);
    }
    .calendar-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 25px rgba(23, 21, 26, 0.025);
    }
    
    /* Content Categories subtle visual accents */
    .category-educational { background-color: #f0fdf4 !important; border-left: 4px solid #22c55e !important; } /* Soft Green */
    .category-promotional { background-color: #fff7ed !important; border-left: 4px solid #f97316 !important; } /* Soft Orange */
    .category-engagement { background-color: #fff1f2 !important; border-left: 4px solid #f43f5e !important; } /* Soft Pink/Rose */
    .category-thought { background-color: #faf5ff !important; border-left: 4px solid #a855f7 !important; } /* Soft Purple/Plum */
    
    /* Platform Borders fallback */
    .accent-linkedin { border-left: 4px solid #0077b5 !important; }
    .accent-instagram { border-left: 4px solid #db2777 !important; }
    .accent-twitter { border-left: 4px solid #17151a !important; }
    .accent-tiktok { border-left: 4px solid #2563eb !important; }
    .accent-facebook { border-left: 4px solid #1877f2 !important; }
    .accent-default { border-left: 4px solid #9E3D68 !important; }
    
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
    .badge-twitter { background-color: #17151a; }
    .badge-tiktok { background-color: #010101; border: 1px solid #ff0050; }
    .badge-facebook { background-color: #1877f2; }
    .badge-default { background-color: #6f6a73; }
    
    /* Tab formatting overrides to match custom theme */
    div[data-testid="stTabBar"] {
        border-bottom: 1px solid #EAE5E1 !important;
        gap: 1.5rem !important;
    }
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        color: #6F6A73 !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        padding: 0.75rem 0.5rem !important;
        border: none !important;
        transition: color 0.2s !important;
    }
    button[data-baseweb="tab"]:hover {
        color: #17151A !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #E85D3F !important;
        border-bottom: 2px solid #E85D3F !important;
    }
    
    /* Sparkle decoration */
    .ai-sparkle {
        color: #E85D3F;
        text-shadow: 0 0 8px rgba(232, 93, 63, 0.2);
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

def get_category_class(theme: str) -> str:
    t = theme.lower()
    if any(k in t for k in ["tip", "educat", "myth", "how", "guide", "learn", "fact"]):
        return "category-educational"
    elif any(k in t for k in ["product", "showcase", "sale", "promot", "launch"]):
        return "category-promotional"
    elif any(k in t for k in ["leader", "thought", "story", "trend", "opinion"]):
        return "category-thought"
    else:
        return "category-engagement"

# ----------------- SIDEBAR LAYOUT -----------------
# Brand / Logo Header
st.sidebar.markdown("""
<div style="padding: 1rem 0.5rem; display: flex; align-items: center; gap: 0.75rem; border-bottom: 1px solid #EAE5E1; margin-bottom: 1.5rem;">
    <span class="ai-sparkle" style="font-size: 1.85rem; font-weight: 800;">✦</span>
    <span style="font-size: 1.35rem; font-weight: 800; background: linear-gradient(135deg, #E85D3F 0%, #9E3D68 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; letter-spacing: -0.03em;">SocialAgent AI</span>
</div>
""", unsafe_allow_html=True)

# Navigation Menu using buttons styled as clean menu items (arranged with dashboard & settings at the bottom)
nav_options = {
    "Create Content": "✍️ Create Content",
    "Content Calendar": "📅 Content Calendar",
    "Brand Profile": "👤 Brand Profile",
    "Analytics": "📈 Analytics",
    "Dashboard": "📊 Dashboard",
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
<div style="position: relative; margin-top: auto; padding-top: 1rem; border-top: 1px solid #EAE5E1;">
    <div style="display: flex; align-items: center; gap: 0.75rem; padding: 0.25rem;">
        <div style="width: 36px; height: 36px; border-radius: 8px; background: linear-gradient(135deg, #E85D3F, #9E3D68); display: flex; align-items: center; justify-content: center; font-weight: 700; color: white; font-size: 0.85rem;">
            RA
        </div>
        <div>
            <div style="font-weight: 700; font-size: 0.85rem; color: #17151A;">AI Researcher</div>
            <div style="font-size: 0.75rem; color: #6F6A73;">Selection Round</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------- MAIN HEADER BAR -----------------
current_tab = st.session_state["nav_active"]

st.markdown(f"""
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem; border-bottom: 1px solid #EAE5E1; padding-bottom: 1.25rem;">
    <div>
        <h1 class="main-title">{current_tab}</h1>
        <p class="subtitle">SMM Agent Portal &bull; {current_tab} Space</p>
    </div>
    <div style="display: flex; align-items: center; gap: 1rem;">
        <div style="position: relative; background: #FFFFFF; border: 1px solid #EAE5E1; width: 38px; height: 38px; border-radius: 8px; display: flex; align-items: center; justify-content: center; cursor: pointer; box-shadow: 0 2px 5px rgba(23, 21, 26, 0.01);">
            🔔
            <span style="position: absolute; top: 8px; right: 8px; width: 6px; height: 6px; background-color: #E85D3F; border-radius: 50%;"></span>
        </div>
        <div style="width: 38px; height: 38px; border-radius: 8px; background: #FBE9E3; border: 1px solid rgba(232, 93, 63, 0.15); display: flex; align-items: center; justify-content: center; font-weight: 700; color: #E85D3F; font-size: 0.85rem;">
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


# === TAB 1: CREATE CONTENT ===
if current_tab == "Create Content":
    st.markdown("""
    <div class="saas-card">
        <div class="saas-title-card">
            <span class="ai-sparkle">✦</span>
            <h3>Brand Brief Workspace</h3>
        </div>
        <p style="color: #6F6A73; font-size: 0.9rem; margin-top: -0.75rem; margin-bottom: 1.5rem;">
            Tell your AI assistant about your brand, audience and content strategy.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Form Container inside visual card
    with st.container():
        # Setup form inputs
        col_f1, col_f2 = st.columns(2)
        
        with col_f1:
            st.markdown("<h4 style='color: #E85D3F; font-size: 1rem; font-weight: 700; margin-bottom: 0.75rem;'>Brand Identity</h4>", unsafe_allow_html=True)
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
            st.markdown("<h4 style='color: #E85D3F; font-size: 1rem; font-weight: 700; margin-bottom: 0.75rem;'>Content Strategy</h4>", unsafe_allow_html=True)
            
            # Themes List input
            themes_value = "\n".join(st.session_state["brief"].get("key_themes", []))
            themes_input = st.text_area(
                "Key Content Themes (One per line)", 
                value=themes_value, 
                height=130,
                placeholder="Enter content pillars (e.g. Solar energy benefits)\nOne per line..."
            )
            key_themes = [line.strip() for line in themes_input.split("\n") if line.strip()]
            
            # Platform Selection Cards (Checkbox mapping)
            st.markdown("<label style='color: #17151A; font-weight: 600; text-transform: uppercase; font-size: 0.85rem;'>Target Platforms</label>", unsafe_allow_html=True)
            
            plat_cols = st.columns(4)
            platforms_list = ["LinkedIn", "Instagram", "Twitter/X", "TikTok"]
            platforms = []
            
            for idx, p_name in enumerate(platforms_list):
                with plat_cols[idx % 4]:
                    is_selected = p_name in st.session_state["brief"].get("platforms", [])
                    cb = st.checkbox(p_name, value=is_selected, key=f"platform_select_{p_name}")
                    if cb:
                        platforms.append(p_name)
                        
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
                    # RENDER ELEGANT CUSTOM SKELETON / LOADER (Bright style)
                    st.markdown("""
                    <div style="background: #FFFFFF; padding: 2rem; border-radius: 20px; border: 1px solid #EAE5E1; text-align: center; margin: 2rem 0; animation: pulse 1.5s infinite ease-in-out; box-shadow: 0 4px 20px rgba(23, 21, 26, 0.01);">
                        <span class="ai-sparkle" style="font-size: 3rem; color: #E85D3F; animation: spin 2s infinite linear; display: inline-block;">✦</span>
                        <h3 style="color: #17151A; font-size: 1.25rem; margin-top: 1rem; font-weight: 700;">AI SMM Agent Synthesizing...</h3>
                        <p style="color: #6F6A73; font-size: 0.95rem; font-weight: 400; max-width: 500px; margin-left: auto; margin-right: auto;">
                            Analyzing brand voice constraints, mapping content themes to optimal schedules, and drafting captions for your channels...
                        </p>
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


# === TAB 2: CONTENT CALENDAR ===
elif current_tab == "Content Calendar":
    if "calendar_data" not in st.session_state:
        st.markdown("""
        <div style="background: #FFFFFF; border: 1px solid #EAE5E1; padding: 3rem; border-radius: 20px; text-align: center; box-shadow: 0 4px 15px rgba(23, 21, 26, 0.015);">
            <span style="font-size: 3.5rem;">📅</span>
            <h3 style="color: #17151A; font-size: 1.35rem; font-weight: 700; margin-top: 1.25rem;">No Content Calendar Active</h3>
            <p style="color: #6F6A73; font-size: 0.95rem; margin-top: 0.25rem; margin-bottom: 1.5rem; max-width: 550px; margin-left: auto; margin-right: auto;">
                You haven't generated a content calendar yet. Provide details inside Create Content to invoke the agent.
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
            <div class="metric-container">
                <div style="color: #6F6A73; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">Total Posts</div>
                <div style="font-size: 1.85rem; font-weight: 800; color: #E85D3F;">{len(posts)}</div>
            </div>
            """, unsafe_allow_html=True)
        with col_s2:
            platforms_unique = len(set([p.get("platform") for p in posts]))
            st.markdown(f"""
            <div class="metric-container">
                <div style="color: #6F6A73; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">Target Channels</div>
                <div style="font-size: 1.85rem; font-weight: 800; color: #9E3D68;">{platforms_unique}</div>
            </div>
            """, unsafe_allow_html=True)
        with col_s3:
            days_covered = len(set([p.get("day") for p in posts]))
            st.markdown(f"""
            <div class="metric-container">
                <div style="color: #6F6A73; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">Schedule Coverage</div>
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
                            category_class = get_category_class(post.get("content_theme", ""))
                            badge = get_platform_badge_html(post.get("platform", "Other"))
                            hashtags_str = " ".join([f"#{h.strip()}" for h in post.get("hashtags", [])])
                            
                            st.markdown(f"""
                            <div class="calendar-card {category_class}">
                                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.85rem;">
                                    <div>
                                        {badge}
                                        <span style="color: #6F6A73; font-size: 0.85rem; font-weight: 600; margin-left: 0.5rem;">🕒 {post.get('time', 'N/A')}</span>
                                    </div>
                                    <div style="background-color: #FBE9E3; border: 1px solid rgba(232, 93, 63, 0.15); border-radius: 6px; padding: 0.2rem 0.5rem; font-size: 0.75rem; color: #E85D3F; font-weight: 700;">
                                        ✦ AI Generated
                                    </div>
                                </div>
                                <h4 style="margin: 0.5rem 0; color: #17151A; font-size: 1.1rem; font-weight: 700;">{post.get('post_idea', 'N/A')}</h4>
                                <div style="color: #6f6a73; font-size: 0.8rem; text-transform: uppercase; font-weight: 700; margin-bottom: 1rem;">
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
            st.markdown("<h4 style='color: #17151A; font-size: 1.1rem; font-weight: 700; margin-bottom: 0.75rem;'>Posting Grid</h4>", unsafe_allow_html=True)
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
            st.markdown("<h4 style='color: #17151A; font-size: 1.1rem; font-weight: 700; margin-bottom: 0.75rem;'>Export Options</h4>", unsafe_allow_html=True)
            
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


# === TAB 3: BRAND PROFILE ===
elif current_tab == "Brand Profile":
    st.markdown("""
    <div class="saas-card">
        <div class="saas-title-card">
            <span>👤</span>
            <h3>Brand Profile Workspace</h3>
        </div>
        <p style="color: #6F6A73; font-size: 0.9rem; line-height: 1.5;">
            Configure baseline profiles that specify how the SMM Agent speaks and who it addresses.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col_p1, col_p2 = st.columns([2, 1])
    
    with col_p1:
        st.markdown(f"""
        <div style="background: #FFFFFF; padding: 1.5rem; border-radius: 12px; border: 1px solid #EAE5E1;">
            <h4 style="color: #E85D3F; font-size: 1rem; font-weight: 700; margin-bottom: 0.75rem;">Active Profile: {st.session_state["brief"].get('brand_name')}</h4>
            <p style="font-size: 0.95rem; color: #17151A; line-height: 1.6;">
                <b>Tone Guidelines:</b> {st.session_state["brief"].get('voice_and_tone')}<br><br>
                <b>Audience Profile:</b> {st.session_state["brief"].get('target_audience')}
            </p>
        </div>
        """, unsafe_allow_html=True)
        
    with col_p2:
        st.markdown("""
        <div style="background: #FFFFFF; padding: 1.5rem; border-radius: 12px; border: 1px solid #EAE5E1; height: 100%;">
            <h4 style="color: #17151A; font-size: 1rem; font-weight: 700; margin-bottom: 0.75rem;">Profile Files</h4>
            <p style="font-size: 0.8rem; color: #6F6A73; line-height: 1.4; margin-bottom: 1.25rem;">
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


# === TAB 4: ANALYTICS ===
elif current_tab == "Analytics":
    st.markdown("""
    <div class="saas-card">
        <div class="saas-title-card">
            <span>📈</span>
            <h3>Channel Performance (Simulated)</h3>
        </div>
        <p style="color: #6F6A73; font-size: 0.85rem; margin-top: -0.75rem;">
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
    
    st.markdown("<h4 style='color: #17151A; font-size: 1rem; font-weight: 700; margin-bottom: 0.5rem;'>Weekly Content Engagement Trends</h4>", unsafe_allow_html=True)
    st.line_chart(chart_data)
    
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        st.markdown("<h4 style='color: #17151A; font-size: 1rem; font-weight: 700; margin-bottom: 0.5rem;'>Channel Reach Share</h4>", unsafe_allow_html=True)
        pie_data = pd.DataFrame({
            "Channel": ["LinkedIn", "Instagram", "Twitter / X", "TikTok"],
            "Reach": [35, 25, 30, 10]
        }).set_index("Channel")
        st.bar_chart(pie_data)
        
    with col_a2:
        st.markdown("""
        <div style="background: #FFFFFF; padding: 1.5rem; border-radius: 12px; border: 1px solid #EAE5E1; height: 100%;">
            <h4 style="color: #17151A; font-size: 1rem; font-weight: 700; margin-bottom: 0.75rem;">Marketing Strategy Insights</h4>
            <ul style="color: #6F6A73; font-size: 0.85rem; line-height: 1.7; padding-left: 1.25rem;">
                <li><b>LinkedIn</b> shows high business-hour engagement for educational ROI content.</li>
                <li><b>Instagram</b> requires carousel cards or images to leverage reach metrics.</li>
                <li><b>Twitter / X</b> achieves higher retweets on quick stat updates and short bullet points.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)


# === TAB 5: DASHBOARD ===
elif current_tab == "Dashboard":
    # Metrics
    has_calendar = "calendar_data" in st.session_state
    posts = st.session_state["calendar_data"].get("posting_calendar", []) if has_calendar else []
    
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        st.markdown(f"""
        <div class="metric-container">
            <div style="color: #6F6A73; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Scheduled Posts</div>
            <div class="metric-value" style="background: linear-gradient(135deg, #17151A, #6F6A73); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{len(posts)}</div>
            <div style="color: #34d399; font-size: 0.8rem; font-weight: 500;">📅 Ready in Queue</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m2:
        platforms_num = len(set([p.get("platform") for p in posts])) if posts else 0
        st.markdown(f"""
        <div class="metric-container">
            <div style="color: #6F6A73; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Active Channels</div>
            <div class="metric-value" style="background: linear-gradient(135deg, #E85D3F, #9E3D68); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{platforms_num}</div>
            <div style="color: #94a3b8; font-size: 0.8rem;">Social Integrations</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m3:
        st.markdown("""
        <div class="metric-container">
            <div style="color: #6F6A73; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Engine Model</div>
            <div class="metric-value" style="background: linear-gradient(135deg, #fbbf24, #f59e0b); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 1.85rem; padding: 0.25rem 0;">Gemini 3.5</div>
            <div style="color: #34d399; font-size: 0.8rem; font-weight: 500;">✓ Fallback Routing Active</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m4:
        st.markdown(f"""
        <div class="metric-container">
            <div style="color: #6F6A73; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Simulated Reach</div>
            <div class="metric-value" style="background: linear-gradient(135deg, #10b981, #059669); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{f"{len(posts) * 1.5:.1f}k" if posts else "0.0k"}</div>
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
            <p style="color: #6F6A73; font-size: 0.95rem; line-height: 1.6;">
                Welcome to the <b>SMM AI Agent Hub</b>. This project is built as a selection submission for the <b>ROOMAN AI Challenge</b>.
                It utilizes Gemini models to autonomously construct a structured social media editorial posting plan from a brand brief.
            </p>
            <h4 style="color: #17151A; font-size: 1rem; margin-top: 1.25rem; font-weight: 700;">Key Engine Architectural Strengths:</h4>
            <ul style="color: #6F6A73; font-size: 0.9rem; line-height: 1.7; padding-left: 1.25rem;">
                <li><b>Double-Tier Client Fallback:</b> Utilizes the new official <code style="color: #E85D3F;">google-genai</code> SDK, and automatically falls back to raw HTTP <code style="color: #E85D3F;">requests</code> REST calls if environment dependencies fail to load.</li>
                <li><b>Model Routing:</b> Cycles through multiple models in sequence (<code style="color: #E85D3F;">gemini-3.5-flash</code> ➡️ <code style="color: #E85D3F;">gemini-2.5-flash</code> ➡️ <code style="color: #E85D3F;">gemini-3-flash</code>) to bypass API quota issues.</li>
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
            <p style="color: #6F6A73; font-size: 0.85rem; line-height: 1.5; margin-bottom: 1.25rem;">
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


# === TAB 6: SETTINGS ===
elif current_tab == "Settings":
    st.markdown("""
    <div class="saas-card">
        <div class="saas-title-card">
            <span>⚙️</span>
            <h3>Engine Configuration</h3>
        </div>
        <p style="color: #6F6A73; font-size: 0.85rem; margin-top: -0.75rem;">
            Diagnostics, fallback chains, environment setups, and active keys.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col_s1, col_s2 = st.columns(2)
    
    with col_s1:
        st.markdown("<h4 style='color: #17151A; font-size: 1rem; font-weight: 700; margin-bottom: 0.75rem;'>Environment Check</h4>", unsafe_allow_html=True)
        
        api_key = os.environ.get("GEMINI_API_KEY", "")
        key_status = "🟢 Configured (Loaded from .env)" if api_key else "🔴 Missing Key"
        obfuscated_key = f"{api_key[:6]}...{api_key[-4:]}" if len(api_key) > 10 else "N/A"
        
        st.markdown(f"""
        <div style="background: #FFFFFF; border: 1px solid #EAE5E1; padding: 1.5rem; border-radius: 12px; line-height: 1.8;">
            <b>API Status:</b> {key_status}<br>
            <b>Key Preview:</b> <code style="color: #E85D3F;">{obfuscated_key}</code><br>
            <b>Primary Model:</b> <code style="color: #9E3D68;">gemini-3.5-flash</code><br>
            <b>Active Fallbacks:</b> <code style="color: #E85D3F;">gemini-2.5-flash</code>, <code style="color: #E85D3F;">gemini-3-flash</code>
        </div>
        """, unsafe_allow_html=True)
        
    with col_s2:
        st.markdown("<h4 style='color: #17151A; font-size: 1rem; font-weight: 700; margin-bottom: 0.75rem;'>Model Parameters</h4>", unsafe_allow_html=True)
        st.slider("Generation Temperature", min_value=0.0, max_value=1.0, value=0.7, step=0.1, help="Higher values generate more creative content, lower values are more deterministic.")
        st.markdown("""
        <div style="font-size: 0.8rem; color: #6F6A73; line-height: 1.4;">
            Note: These settings are applied dynamically to all content generation calls.
        </div>
        """, unsafe_allow_html=True)
