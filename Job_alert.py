import os
import requests
from google import genai

# 1. Keys-a GitHub Secrets-la irunthu edukurom
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
GEMINI_KEY = os.environ["GEMINI_API_KEY"]
SERPAPI_KEY = os.environ["SERPAPI_KEY"]

def fetch_jobs():
    # Google Jobs-la latest openings search panrom
    params = {
        "engine": "google_jobs",
        "q": "Network Engineer OR NOC Engineer OR Network Security OR Cloud Engineer India",
        "chips": "date_posted:today",
        "api_key": SERPAPI_KEY
    }
    response = requests.get("https://serpapi.com", params=params)
    return response.json().get("jobs_results", [])[:10]

def filter_with_ai(jobs):
    if not jobs:
        return None
    
    client = genai.Client(api_key=GEMINI_KEY)
    prompt = f"""
     கீழே உள்ள job list-ல 3 to 5 years experience-க்கு பொருத்தமான India jobs-ஐ மட்டும் filter பண்ணு.
    ஒவ்வொரு job-க்கும்:
    - Company Name
    - Role & Location
    - Key Skills & Apply Link
    சுருக்கமாக, clean-ஆ Telegram message format-ல கொடு. பொருத்தமான job இல்லைனா 'NO_JOBS' என்று மட்டும் சொல்லு.
    
    Jobs Data: {jobs}
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text

def send_telegram(message):
    if not message or "NO_JOBS" in message:
        return
    url = f"https://telegram.org{TELEGRAM_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": message})

if __name__ == "__main__":
    jobs = fetch_jobs()
    filtered_msg = filter_with_ai(jobs)
    send_telegram(filtered_msg)
