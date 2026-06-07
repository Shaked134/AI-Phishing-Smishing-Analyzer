import sys
import time
import os
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# הגדרת קידוד לעברית
sys.stdout.reconfigure(encoding='utf-8')


class PhishingReport(BaseModel):
    is_phishing: bool
    risk_score: int
    verdict: str
    analysis_details: str
    Recommendations: str


class PhishingAnalyzer:
    def __init__(self):
        # טעינת המפתח ממשתנה סביבה (בטוח יותר ל-GitHub)
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("לא נמצא API Key! יש להגדיר משתנה סביבה בשם GEMINI_API_KEY.")
        self.client = genai.Client(api_key=api_key)
        self.model_name = "gemini-2.0-flash"

    def analyze_message(self, phone_number: str, message_text: str, link: str) -> PhishingReport:
        prompt = f"""
        You are a cyber security expert. Analyze this message for phishing:
        - Sender: {phone_number}
        - Content: {message_text}
        - Link: {link}

        If malicious, the 'verdict' field MUST be exactly 'הודעה זדונית'.
        """

        # מנגנון ניסיונות חוזרים (Retry Mechanism)
        for attempt in range(3):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=PhishingReport,
                        temperature=0.1
                    ),
                )
                return PhishingReport.model_validate_json(response.text)

            except Exception as e:
                error_str = str(e)
                # טיפול בשגיאות עומס (503) או מכסה (429)
                if ("503" in error_str or "429" in error_str) and attempt < 2:
                    print(f"עומס או מכסה מלאה, מנסה שוב בעוד 5 שניות... (ניסיון {attempt + 1})")
                    time.sleep(5)
                    continue
                else:
                    raise e


if __name__ == "__main__":
    # ודאי שהגדרת ב-Terminal: export GEMINI_API_KEY="הקוד_שלך_כאן"
    try:
        analyzer = PhishingAnalyzer()
        phone = input("שם השולח: ")
        text = input("תוכן ההודעה: ")
        url = input("קישור: ")

        report = analyzer.analyze_message(phone, text, url)
        print(f"\n--- תוצאות הניתוח ---")
        print(f"החלטה: {report.verdict}")
        print(f"פירוט: {report.analysis_details}")
    except Exception as e:
        print(f"קרתה שגיאה בתקשורת עם ה-AI: {e}")