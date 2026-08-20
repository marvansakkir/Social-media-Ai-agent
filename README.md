# Social Media AI Agent 🚀

A beginner-friendly, high-aesthetic AI agent designed for the **ROOMAN 24-Hour AI Agent Challenge**. 

This agent automates the generation of a cohesive 7-day social media posting calendar (including optimal times, topics, structured captions, and hashtags) from a brand brief (representing target audience, voice, themes, and platforms). It features **automated model fallback API routing**, dual client support (Official SDK and raw REST API), and a choice between an interactive CLI or a premium Streamlit Web UI.

---

## Key Features

1. **Brand Contextualization**: Adapts to any brand brief (voice/tone, pillars/themes, target audience, and specific platforms).
2. **Automated Model Fallback Chain**: 
   - Primary: `gemini-3.5-flash`
   - Backup 1: `gemini-2.5-flash`
   - Backup 2: `gemini-3-flash`
   - Automatically catches exceptions (e.g. rate limits, regional unavailability, API service disruptions) and falls back to the next model in sequence.
3. **Bulletproof Client Architecture**: Attempts execution via the official `google-genai` SDK. If the package is missing or fails due to environment mismatches, it falls back to direct REST requests via the `requests` library.
4. **Dual Interfaces**:
   - **Terminal CLI**: Quick generation that automatically exports results to both JSON (`content_calendar.json`) and beautiful Markdown (`content_calendar.md`).
   - **Premium Web UI**: Responsive Streamlit dashboard with custom dark-mode styling, day-by-day slide tabs, metric cards, copy-to-clipboard fields, and multi-format download capabilities (Markdown, CSV, JSON).

---

## Directory Structure

```text
├── agent.py                    # Core agent engine with fallback chains
├── app.py                      # Premium Streamlit Web Application
├── cli_agent.py                # Command-line interface runner
├── brand_brief_template.json   # Base brief JSON template
├── requirements.txt            # Project dependencies
└── README.md                   # Setup and documentation (this file)
```

---

## Setup & Installation

### Prerequisites
- **Python 3.10** or higher is required.

### 1. Install Dependencies
Navigate to the project root and run:
```bash
pip install -r requirements.txt
```

### 2. Configure Your API Key
You can configure your Gemini API Key in two ways:
* **Option A (Recommended)**: Create a `.env` file in the root directory:
  ```env
  GEMINI_API_KEY=your_actual_gemini_api_key_here
  ```
* **Option B**: Pass it dynamically at runtime inside the Web UI or enter it when prompted by the CLI.

---

## How to Run

### Interface 1: Command Line (CLI)
To run the CLI with the default EcoSpark Energy template brief:
```bash
python cli_agent.py
```
To run with a custom brand brief JSON:
```bash
python cli_agent.py path/to/your_brief.json
```
The CLI will generate the content plan, print a brief summary, and output:
1. `content_calendar.json` (Structured data)
2. `content_calendar.md` (Formatted markdown document)

### Interface 2: Premium Web UI (Streamlit)
To launch the interactive dashboard, run:
```bash
streamlit run app.py
```
This will start the local server and open the app in your browser at `http://localhost:8501`. 
* Select the **Use EcoSpark Preset Template** checkbox to auto-fill sample values.
* Customize the brand parameters or upload details directly.
* Input your Gemini API key in the sidebar.
* Click **Generate Content Calendar** to generate and download content as CSV, Markdown, or JSON.

---

## Brand Brief Schema (JSON)

When customizing the JSON input files, follow this structure:
```json
{
  "brand_name": "Brand Name Here",
  "voice_and_tone": "Description of the voice (e.g. bold, witty, technical)",
  "target_audience": "Describe target demographics and pain points",
  "key_themes": [
    "Content theme pillar 1",
    "Content theme pillar 2"
  ],
  "platforms": [
    "LinkedIn",
    "Instagram",
    "Twitter/X"
  ]
}
```

---

## Engineering Design Tradeoffs & Choices

### 1. Robustness vs. Dependency Size
- **Choice**: Implemented a **Dual Client** design. If `google-genai` fails to load due to python installation issues on the reviewer's side, `agent.py` automatically falls back to utilizing raw HTTP POST requests via the standard `requests` library.
- **Tradeoff**: Increases lines of code in `agent.py`, but guarantees the code works end-to-end regardless of pip package alignment.

### 2. Output Formatting (JSON Mode vs. Prompt Engineering)
- **Choice**: Enforced both `response_mime_type="application/json"` (via SDK/REST configurations) and an explicit structural JSON instruction inside the system prompt.
- **Tradeoff**: Strict format requirements sometimes lead to model refusal on smaller models, but using Gemini's Native JSON enforcement minimizes syntax errors.

### 3. Model Fallback Choice
- **Choice**: The fallback flow goes: `gemini-3.5-flash` -> `gemini-2.5-flash` -> `gemini-3-flash`.
- **Reasoning**: `gemini-3.5-flash` offers the best instruction-following for JSON structures. `gemini-2.5-flash` and `gemini-3-flash` are fast, cost-effective backup choices that ensure the agent executes successfully even if rate limits or service quotas block the primary model.

---

## Sample Output Preview (EcoSpark Energy)

Here is an example of what is generated:

### Day 1: LinkedIn (09:00 AM)
- **Theme**: Solar energy benefits and ROI
- **Post Concept**: Explain the long-term ROI of solar panels.
- **Caption**:
  > Solar panels aren't just a sustainability upgrade—they're one of the highest-yield financial assets you can add to your home. ☀️
  >
  > While the initial investment might seem substantial, solar panels typically pay for themselves within 6-8 years, providing a direct hedge against rising utility rates. Plus, homes with solar installations command a premium valuation on the market.
  >
  > Ready to make the switch? Let's talk energy savings.
- **Hashtags**: `#SolarEnergy`, `#RenewableEnergy`, `#ROI`, `#CleanTech`
