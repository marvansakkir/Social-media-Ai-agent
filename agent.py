import os
import json
import logging
import requests
from typing import Dict, Any, List, Optional

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

class SocialMediaAgent:
    """
    Core engine for the Social Media Content Generator.
    Coordinates API requests to Gemini models with automated fallback logic.
    """
    def __init__(self, api_key: Optional[str] = None):
        # Resolve API Key: passed-in value, then environment variables
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        
        # Fallback model chain in order of preference
        self.models = [
            "gemini-3.5-flash",
            "gemini-2.5-flash",
            "gemini-3-flash",
            "gemini-2.0-flash",
            "gemini-1.5-flash"
        ]

    def set_api_key(self, api_key: str):
        """Dynamically update the API key."""
        self.api_key = api_key

    def _generate_prompt(self, brief: Dict[str, Any]) -> str:
        """Helper to structure the brand brief into the final prompt."""
        themes_str = "\n".join([f"- {theme}" for theme in brief.get("key_themes", [])])
        platforms_str = ", ".join(brief.get("platforms", []))
        
        prompt = f"""
Brand Name: {brief.get('brand_name', 'Unnamed Brand')}
Voice and Tone: {brief.get('voice_and_tone', 'Professional and informative')}
Target Audience: {brief.get('target_audience', 'General Public')}

Key Content Pillars/Themes:
{themes_str}

Requested Target Platforms:
{platforms_str}

Based on this information, generate a week of content ideas, structured captions, and a posting plan.
Keep output on-brand, non-repetitive, and ensure it covers all requested platforms appropriately.
"""
        return prompt

    def _get_system_instructions(self) -> str:
        return """
You are an expert Social Media Manager and Content Strategist.
Your job is to generate a comprehensive, highly engaging, and cohesive 7-day social media content calendar based on a brand brief.

You MUST follow these rules:
1. Stay strictly on-brand: match the voice, tone, themes, and target audience specified in the brand brief.
2. Avoid repetition: vary the post formats (e.g., educational tips, stories, questions, product showcases, myth-busting) and themes across the days.
3. Structure the calendar for multiple platforms (e.g., if LinkedIn, Twitter/X, and Instagram are requested, generate appropriate posts for each platform. Usually, generate at least 1-2 posts per day distributed among the requested platforms, totaling at least 7-10 posts over the week).
4. Each post must have:
   - A day of the week (Monday-Sunday)
   - An optimal posting time (e.g., "09:00 AM", "02:00 PM", "06:30 PM") based on typical platform engagement
   - The platform (from the requested list)
   - The key content theme it aligns with
   - A short description of the post idea
   - The final caption (formatted with line breaks and appropriate spacing for readability)
   - A list of relevant hashtags (excluding the '#' character from the array elements)

You MUST respond ONLY with a valid JSON object matching this schema:
{
  "posting_calendar": [
    {
      "day": "string (Monday, Tuesday, etc.)",
      "time": "string (optimal posting time, e.g., 09:00 AM)",
      "platform": "string (one of the brand's platforms)",
      "content_theme": "string (one of the brand's key themes)",
      "post_idea": "string (description of the post concept)",
      "caption": "string (the full text of the caption, properly formatted)",
      "hashtags": ["string", "string"]
    }
  ]
}
Do not wrap your response in markdown formatting or ```json codeblocks. Output ONLY the raw JSON string.
"""

    def generate_calendar(self, brief: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generates the content calendar.
        Attempts to call models in the fallback order.
        """
        if not self.api_key:
            raise ValueError("Gemini API Key is missing. Please set GEMINI_API_KEY environment variable or provide it in the input.")

        prompt = self._generate_prompt(brief)
        system_instruction = self._get_system_instructions()

        errors = []
        for model in self.models:
            logger.info(f"Attempting content generation using model: {model}")
            try:
                # 1. First attempt: Modern google-genai SDK
                content = self._call_sdk_genai(model, prompt, system_instruction)
                if content:
                    parsed_json = self._parse_json_response(content)
                    if parsed_json:
                        logger.info(f"Successfully generated calendar using model: {model}")
                        return parsed_json
            except Exception as e:
                err_msg = f"SDK GenAI call failed for model {model}: {str(e)}"
                logger.warning(err_msg)
                errors.append(err_msg)

            try:
                # 2. Second attempt: Direct REST API (absolute fallback, highly robust)
                content = self._call_rest_api(model, prompt, system_instruction)
                if content:
                    parsed_json = self._parse_json_response(content)
                    if parsed_json:
                        logger.info(f"Successfully generated calendar via REST API using model: {model}")
                        return parsed_json
            except Exception as e:
                err_msg = f"REST API fallback failed for model {model}: {str(e)}"
                logger.warning(err_msg)
                errors.append(err_msg)

        # If we reach here, all models and methods failed
        raise RuntimeError(f"All models and methods failed to generate content. Errors: {'; '.join(errors)}")

    def _call_sdk_genai(self, model: str, prompt: str, system_instruction: str) -> Optional[str]:
        """Calls the modern google-genai SDK if available."""
        try:
            from google import genai
            from google.genai import types
        except ImportError:
            logger.debug("google-genai SDK not imported, skipping SDK call.")
            return None

        client = genai.Client(api_key=self.api_key)
        
        # Configure model parameters
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            temperature=0.7,
        )

        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=config,
        )
        return response.text

    def _call_rest_api(self, model: str, prompt: str, system_instruction: str) -> str:
        """Direct REST API call bypassing libraries."""
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.api_key}"
        headers = {"Content-Type": "application/json"}
        
        # Build the payload according to Google Gemini API specifications
        payload = {
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ],
            "systemInstruction": {
                "parts": [{"text": system_instruction}]
            },
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.7
            }
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if response.status_code != 200:
            raise RuntimeError(f"HTTP {response.status_code}: {response.text}")
            
        res_json = response.json()
        
        # Extract text from response candidate parts
        try:
            candidates = res_json.get("candidates", [])
            if not candidates:
                raise ValueError("No candidates found in Gemini API response.")
            parts = candidates[0].get("content", {}).get("parts", [])
            if not parts:
                raise ValueError("No parts found in Gemini API response candidate.")
            return parts[0].get("text", "")
        except (KeyError, IndexError) as e:
            raise RuntimeError(f"Failed to parse API response structure: {str(e)}. Response: {res_json}")

    def _parse_json_response(self, text: str) -> Optional[Dict[str, Any]]:
        """Parses and sanitizes the JSON response from Gemini."""
        if not text:
            return None
            
        text_clean = text.strip()
        
        # Locate the outer JSON block boundaries (robust JSON extraction)
        first_curly = text_clean.find('{')
        last_curly = text_clean.rfind('}')
        if first_curly != -1 and last_curly != -1 and last_curly > first_curly:
            text_clean = text_clean[first_curly:last_curly+1]
        else:
            # Remove potential markdown block wraps if curly braces are not found
            if text_clean.startswith("```json"):
                text_clean = text_clean[7:]
            elif text_clean.startswith("```"):
                text_clean = text_clean[3:]
            if text_clean.endswith("```"):
                text_clean = text_clean[:-3]
            text_clean = text_clean.strip()

        try:
            data = json.loads(text_clean)
            if "posting_calendar" in data:
                return data
            else:
                # If it's a list directly or missing the key, wrap it
                if isinstance(data, list):
                    return {"posting_calendar": data}
                return {"posting_calendar": [data]}
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {str(e)}. Text: {text_clean}")
            return None
