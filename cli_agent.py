import os
import json
import sys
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

def safe_print(*args, **kwargs):
    """Helper to print text safely on terminals with limited encoding support (e.g., Windows CP1252)."""
    try:
        print(*args, **kwargs)
    except UnicodeEncodeError:
        encoding = sys.stdout.encoding or 'utf-8'
        safe_args = []
        for arg in args:
            if isinstance(arg, str):
                safe_args.append(arg.encode(encoding, errors='replace').decode(encoding))
            else:
                safe_args.append(arg)
        print(*safe_args, **kwargs)


def load_brief(file_path: str) -> dict:
    """Loads brand brief from a JSON file."""
    if not os.path.exists(file_path):
        print(f"Error: Brief file not found at '{file_path}'.")
        print("Please create one using the template 'brand_brief_template.json'.")
        sys.exit(1)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON in brief file '{file_path}': {e}")
        sys.exit(1)

def save_output_markdown(calendar_data: dict, output_path: str, brief: dict):
    """Saves the generated calendar to a beautifully formatted Markdown file."""
    posts = calendar_data.get("posting_calendar", [])
    
    markdown_content = f"""# Social Media Content Calendar

Generated for: **{brief.get('brand_name', 'Unnamed Brand')}**
Voice/Tone: *{brief.get('voice_and_tone', 'N/A')}*

---

## 7-Day Posting Schedule

"""
    # Group by day
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    for target_day in days:
        day_posts = [p for p in posts if p.get("day", "").strip().lower() == target_day.lower()]
        if not day_posts:
            continue
            
        markdown_content += f"### 📅 {target_day}\n\n"
        for idx, post in enumerate(day_posts, 1):
            hashtags_str = " ".join([f"#{h.strip()}" for h in post.get("hashtags", [])])
            markdown_content += f"#### Post {idx}: {post.get('platform', 'N/A')} - {post.get('time', 'N/A')}\n"
            markdown_content += f"- **Theme:** {post.get('content_theme', 'N/A')}\n"
            markdown_content += f"- **Concept:** {post.get('post_idea', 'N/A')}\n"
            markdown_content += f"- **Caption:**\n"
            markdown_content += f"  > {post.get('caption', 'N/A').replace(chr(10), chr(10) + '  > ')}\n\n"
            if hashtags_str:
                markdown_content += f"  {hashtags_str}\n\n"
            markdown_content += "---\n\n"
            
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown_content.strip() + "\n")
    print(f"Saved Markdown calendar to: {output_path}")

def save_output_json(calendar_data: dict, output_path: str):
    """Saves the raw JSON output for programmatic use."""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(calendar_data, f, indent=2, ensure_ascii=False)
    print(f"Saved JSON calendar to: {output_path}")

def main():
    print("====================================================")
    print("           SOCIAL MEDIA AI AGENT CLI                ")
    print("====================================================")
    
    # 1. Resolve API Key
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("\n[!] GEMINI_API_KEY environment variable not found.")
        api_key = input("Please enter your Gemini API Key: ").strip()
        if not api_key:
            print("Error: API Key is required to run the agent.")
            sys.exit(1)
    else:
        print("\n[+] Found Gemini API key in environment variables.")

    # 2. Ask for brand brief location
    brief_file = "brand_brief_template.json"
    if len(sys.argv) > 1:
        brief_file = sys.argv[1]
    
    if brief_file == "brand_brief_template.json" and not os.path.exists(brief_file):
        print(f"\n[!] Template brief not found. Let's create one first.")
        # Default fallback
        brief = {
            "brand_name": "EcoSpark Energy",
            "voice_and_tone": "Inspiring, educational, optimistic, and slightly witty. Speak with authority but remain highly accessible.",
            "target_audience": "Environmentally-conscious homeowners, tech enthusiasts, eco-friendly businesses, and people looking to reduce their carbon footprint and energy bills.",
            "key_themes": [
                "Solar energy benefits and ROI",
                "Easy daily sustainability tips",
                "EcoSpark product showcases (smart home integration)",
                "Busting common renewable energy myths"
            ],
            "platforms": [
                "LinkedIn",
                "Instagram",
                "Twitter/X"
            ]
        }
        with open(brief_file, 'w', encoding='utf-8') as f:
            json.dump(brief, f, indent=2)
        print(f"[+] Created starter brief at '{brief_file}'")
    else:
        print(f"\n[+] Loading brand brief from '{brief_file}'...")
        brief = load_brief(brief_file)

    safe_print("\n--- Brand Summary ---")
    safe_print(f"Name: {brief.get('brand_name')}")
    safe_print(f"Tone: {brief.get('voice_and_tone')}")
    safe_print(f"Target: {brief.get('target_audience')}")
    safe_print(f"Themes: {', '.join(brief.get('key_themes', []))}")
    safe_print(f"Platforms: {', '.join(brief.get('platforms', []))}")
    safe_print("---------------------\n")

    print("[*] Initializing Social Media Agent...")
    agent = SocialMediaAgent(api_key=api_key)
    
    print("[*] Generating 7-day posting calendar...")
    try:
        calendar = agent.generate_calendar(brief)
        print("\n[+] Generation Successful!\n")
        
        # Display summary in terminal
        posts = calendar.get("posting_calendar", [])
        print(f"Generated {len(posts)} content posts for the week:")
        for post in posts:
            safe_print(f"- [{post.get('day')}] {post.get('platform')} ({post.get('time')}): {post.get('post_idea')[:50]}...")
            
        # Save output
        save_output_json(calendar, "content_calendar.json")
        save_output_markdown(calendar, "content_calendar.md", brief)
        print("\n[+] Run complete! Open content_calendar.md to inspect the posts.\n")
        
    except Exception as e:
        safe_print(f"\n[-] Critical Error occurred during execution: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
