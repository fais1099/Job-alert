import os
import requests
from google import genai

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"].strip()
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"].strip()
GEMINI_KEY = os.environ["GEMINI_API_KEY"].strip()
SERPAPI_KEY = os.environ["SERPAPI_KEY"].strip()

def fetch_jobs():
    api_url = "https://" + "serpapi.com" + "/search.json"
    params = {
        "engine": "google_jobs",
        "q": "Network Engineer OR NOC Engineer OR Network Security OR Cloud Engineer India",
        "chips": "date_posted:today",
        "api_key": SERPAPI_KEY
    }
    response = requests.get(api_url, params=params)
    
    if response.status_code != 200:
        print("SerpApi Error:", response.status_code, response.text[:300])
        return []
        
    data = response.json()
    return data.get("jobs_results", [])[:10]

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
        print("Innaiku pudhu matching jobs illa.")
        return
        
    tg_url = "https://" + "api.telegram.org" + f"/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }
    res = requests.post(tg_url, data=payload)
    print("Telegram Status:", res.status_code, res.text[:200])

if __name__ == "__main__":
    print("Jobs search start aaguthu...")
    jobs = fetch_jobs()
    print("Total jobs found:", len(jobs))
    filtered_msg = filter_with_ai(jobs)
    send_telegram(filtered_msg)
