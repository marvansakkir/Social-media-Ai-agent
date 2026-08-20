import streamlit as st
import json
import pandas as pd
import os
from io import BytesIO
from agent import SocialMediaAgent

# Set Page Config
st.set_page_config(
    page_title="Social Media AI Agent",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Glassmorphism & Harmonious Colors)
st.markdown("""
<style>
    /* Main Layout Styling */
    .stApp {
        background-color: #0f172a;
        color: #f8fafc;
    }
    
    /* Header Gradient */
    .main-title {
        background: linear-gradient(135deg, #38bdf8 0%, #a855f7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        color: #94a3b8;
        font-size: 1.15rem;
        margin-bottom: 2rem;
    }
    
    /* Sidebar Styles */
    section[data-testid="stSidebar"] {
        background-color: #1e293b !important;
        border-right: 1px solid #334155;
    }
    
    /* Content Card */
    .post-card {
        background-color: #1e293b;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #334155;
        margin-bottom: 1rem;
        transition: transform 0.2s, border-color 0.2s;
    }
    .post-card:hover {
        transform: translateY(-2px);
        border-color: #6366f1;
    }
    
    /* Platform Badges */
    .badge {
        display: inline-block;
        padding: 0.25rem 0.6rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        margin-right: 0.5rem;
        color: white;
    }
    .badge-linkedin { background-color: #0077b5; }
    .badge-instagram { background: linear-gradient(45deg, #f09433 0%, #e6683c 25%, #dc2743 50%, #cc2366 75%, #bc1888 100%); }
    .badge-twitter { background-color: #1da1f2; }
    .badge-tiktok { background-color: #010101; border: 1px solid #ff0050; }
    .badge-facebook { background-color: #1877f2; }
    .badge-default { background-color: #4b5563; }
    
    /* Key metrics */
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #38bdf8;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to get badge class
def get_platform_badge(platform: str) -> str:
    p = platform.lower().strip()
    if "linkedin" in p:
        return f'<span class="badge badge-linkedin">LinkedIn</span>'
    elif "instagram" in p:
        return f'<span class="badge badge-instagram">Instagram</span>'
    elif "twitter" in p or "x" == p:
        return f'<span class="badge badge-twitter">Twitter/X</span>'
    elif "tiktok" in p:
        return f'<span class="badge badge-tiktok">TikTok</span>'
    elif "facebook" in p:
        return f'<span class="badge badge-facebook">Facebook</span>'
    else:
        return f'<span class="badge badge-default">{platform}</span>'

# Main App Container
st.markdown('<div class="main-title">Social Media AI Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Generate an automated, highly contextual 7-day posting calendar tailored to your brand brief. Powered by Gemini.</div>', unsafe_allow_html=True)

# Sidebar Config
st.sidebar.header("⚙️ Configuration")

# API Key
saved_key = os.environ.get("GEMINI_API_KEY", "")
api_key = st.sidebar.text_input("Gemini API Key", value=saved_key, type="password", help="Provide your Google Gemini API Key. Will fallback to environment variables if left blank.")

# Model list info
st.sidebar.markdown("""
**Model Fallback Chain:**
1. `gemini-3.5-flash` *(Preferred)*
2. `gemini-2.5-flash`
3. `gemini-3-flash`
""")

# Load Preset Template Option
st.sidebar.subheader("Presets")
use_preset = st.sidebar.checkbox("Use EcoSpark Preset Template", value=True)

# ----------------- BRAND BRIEF INPUTS -----------------
st.header("📋 Brand Brief")

# Load template default values
default_brief = {
    "brand_name": "",
    "voice_and_tone": "",
    "target_audience": "",
    "key_themes": [],
    "platforms": ["LinkedIn", "Instagram", "Twitter/X"]
}

if use_preset:
    try:
        with open("brand_brief_template.json", "r", encoding="utf-8") as f:
            default_brief = json.load(f)
    except Exception:
        # Fallback preset if file doesn't exist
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

col1, col2 = st.columns(2)

with col1:
    brand_name = st.text_input("Brand Name", value=default_brief.get("brand_name", ""))
    voice_and_tone = st.text_area("Voice and Tone Description", value=default_brief.get("voice_and_tone", ""), height=100, help="Describe how your brand talks (e.g. professional, sarcastic, energetic, educational).")
    target_audience = st.text_area("Target Audience Description", value=default_brief.get("target_audience", ""), height=100, help="Who are you speaking to? (e.g. B2B decision makers, Gen Z, homeowners).")

with col2:
    # Key Content Themes
    themes_input = st.text_area(
        "Key Content Themes (One per line)", 
        value="\n".join(default_brief.get("key_themes", [])), 
        height=130,
        help="Main topics/pillars of content you want to generate."
    )
    key_themes = [line.strip() for line in themes_input.split("\n") if line.strip()]
    
    # Target Platforms
    all_platforms = ["LinkedIn", "Instagram", "Twitter/X", "TikTok", "Facebook", "YouTube Shorts"]
    platforms = st.multiselect(
        "Target Platforms",
        options=all_platforms,
        default=[p for p in default_brief.get("platforms", []) if p in all_platforms]
    )
    if not platforms:
        platforms = ["LinkedIn", "Twitter/X"]  # default fallback

# Assemble current brief dictionary
current_brief = {
    "brand_name": brand_name,
    "voice_and_tone": voice_and_tone,
    "target_audience": target_audience,
    "key_themes": key_themes,
    "platforms": platforms
}

# ----------------- ACTION BUTTON -----------------
st.write("")
generate_btn = st.button("🚀 Generate Content Calendar", type="primary", use_container_width=True)

# ----------------- AGENT EXECUTION -----------------
if generate_btn:
    if not brand_name:
        st.error("Please enter a Brand Name.")
    elif not voice_and_tone:
        st.error("Please enter Voice and Tone.")
    else:
        # Check API Key
        final_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not final_key:
            st.error("Please enter a Gemini API Key in the sidebar configuration.")
        else:
            with st.spinner("🤖 Social Media Agent is generating your calendar..."):
                try:
                    agent = SocialMediaAgent(api_key=final_key)
                    # Run content generation
                    result = agent.generate_calendar(current_brief)
                    st.session_state["calendar_data"] = result
                    st.session_state["brief"] = current_brief
                    st.success("Calendar generated successfully!")
                except Exception as e:
                    st.error(f"Failed to generate calendar: {e}")

# ----------------- RESULTS VISUALIZATION -----------------
if "calendar_data" in st.session_state:
    data = st.session_state["calendar_data"]
    brief = st.session_state["brief"]
    posts = data.get("posting_calendar", [])

    st.markdown("---")
    st.header("📅 Generated Content Calendar")

    # Metrics Overview
    m_col1, m_col2, m_col3 = st.columns(3)
    with m_col1:
        st.markdown(f'Total Posts: <div class="metric-value">{len(posts)}</div>', unsafe_allow_html=True)
    with m_col2:
        platforms_unique = len(set([p.get("platform") for p in posts]))
        st.markdown(f'Platforms Covered: <div class="metric-value">{platforms_unique}</div>', unsafe_allow_html=True)
    with m_col3:
        days_covered = len(set([p.get("day") for p in posts]))
        st.markdown(f'Days Covered: <div class="metric-value">{days_covered}/7</div>', unsafe_allow_html=True)

    st.write("")

    # Setup Tabs
    tab_overview, tab_daily, tab_export = st.tabs(["📊 Overview", "📅 Day-by-Day Feed", "📥 Export & Downloads"])

    # --- TAB 1: OVERVIEW TABLE ---
    with tab_overview:
        st.subheader("Posting Matrix")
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
        # Sort by day order if possible
        day_mapping = {"Monday": 1, "Tuesday": 2, "Wednesday": 3, "Thursday": 4, "Friday": 5, "Saturday": 6, "Sunday": 7}
        df["DayOrder"] = df["Day"].map(day_mapping).fillna(8)
        df = df.sort_values(by=["DayOrder", "Time"]).drop(columns=["DayOrder"])
        st.dataframe(df, use_container_width=True)

    # --- TAB 2: DAY BY DAY FEED ---
    with tab_daily:
        st.subheader("Content Feed")
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        
        # Day sub-tabs
        day_tabs = st.tabs([f"📅 {day}" for day in days])
        
        for idx, day_tab in enumerate(day_tabs):
            current_day = days[idx]
            with day_tab:
                day_posts = [p for p in posts if p.get("day", "").strip().lower() == current_day.lower()]
                if not day_posts:
                    st.info("No posts scheduled for this day.")
                else:
                    for post_idx, post in enumerate(day_posts, 1):
                        badge_html = get_platform_badge(post.get("platform", "Other"))
                        hashtags_str = " ".join([f"#{h.strip()}" for h in post.get("hashtags", [])])
                        
                        st.markdown(f"""
                        <div class="post-card">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
                                <div>{badge_html} <b>🕒 {post.get('time', 'N/A')}</b></div>
                                <div style="color: #94a3b8; font-size: 0.85rem;">Theme: {post.get('content_theme', 'N/A')}</div>
                            </div>
                            <h4 style="margin-top: 0; color: #38bdf8;">{post.get('post_idea', 'N/A')}</h4>
                            <div style="background-color: #0f172a; padding: 1rem; border-radius: 8px; border: 1px solid #1e293b; margin: 1rem 0; white-space: pre-wrap; font-family: sans-serif; font-size: 0.95rem; line-height: 1.5; color: #e2e8f0;">
{post.get('caption', 'N/A')}

<span style="color: #6366f1;">{hashtags_str}</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Copy caption helper
                        full_post_text = f"{post.get('caption', '')}\n\n{hashtags_str}"
                        st.text_area("Copy caption:", value=full_post_text, height=100, key=f"text_{current_day}_{post_idx}")

    # --- TAB 3: EXPORTS ---
    with tab_export:
        st.subheader("Download Formats")
        
        # 1. Prepare JSON Export
        json_str = json.dumps(data, indent=2, ensure_ascii=False)
        st.download_button(
            label="📥 Download Calendar as JSON",
            data=json_str,
            file_name="social_media_calendar.json",
            mime="application/json",
            use_container_width=True
        )
        
        # 2. Prepare CSV Export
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
        
        # 3. Prepare Markdown Export
        md_content = f"# Social Media Content Calendar\n\nGenerated for: **{brief.get('brand_name')}**\n\n"
        for d in days:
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

        st.subheader("Raw Output Code")
        st.code(json_str, language="json")
