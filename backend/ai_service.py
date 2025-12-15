import google.generativeai as genai
import os
from dotenv import load_dotenv  

load_dotenv()  

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def enhance_bullet_point(raw_text: str) -> str:
    """
    Uses Gemini Flash to professionalize resume bullet points.
    """
    if not GEMINI_API_KEY:
        return "Error: GEMINI_API_KEY not set on server."

    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        prompt = (
            f"Rewrite the following resume bullet point to be professional, "
            f"action-oriented, and metric-driven. Return ONLY the rewritten text, "
            f"no explanations or quotes.\n\nRaw text: {raw_text}"
        )
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"AI Error: {str(e)}"