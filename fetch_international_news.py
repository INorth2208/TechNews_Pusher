import os
import requests
import json
import datetime
import time

# --- Configuration ---
THENEWSAPI_KEY = os.environ.get("THENEWSAPI_KEY")
SERVERCHAN_SENDKEY = os.environ.get("SERVERCHAN_SENDKEY")
FEISHU_WEBHOOK = os.environ.get("FEISHU_WEBHOOK")

# --- Helper Functions (Copied from main.py, with slight modifications if needed) ---
def check_env_vars():
    """Checks if all necessary environment variables are set."""
    missing_vars = []
    if not THENEWSAPI_KEY:
        missing_vars.append("THENEWSAPI_KEY")
    if not SERVERCHAN_SENDKEY:
        missing_vars.append("SERVERCHAN_SENDKEY")
    if not FEISHU_WEBHOOK:
        missing_vars.append("FEISHU_WEBHOOK")

    if missing_vars:
        print(f"Error: Missing environment variables: {', '.join(missing_vars)}")
        print("Please set them before running the script.")
        exit(1)

def push_to_wechat(title, content):
    """Pushes a message to WeChat via Server酱."""
    if not SERVERCHAN_SENDKEY:
        print("SERVERCHAN_SENDKEY is not set. Skipping WeChat push.")
        return

    url = f"https://sctapi.ftqq.com/{SERVERCHAN_SENDKEY}.send"
    headers = {"Content-Type": "application/json"}
    payload = {
        "title": title,
        "desp": content
    }
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        response.raise_for_status()
        print(f"WeChat push successful: {response.json()}")
    except requests.exceptions.RequestException as e:
        print(f"Error pushing to WeChat: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"WeChat API response: {e.response.text}")

def push_to_feishu(title, content):
    """Pushes a message to Feishu via webhook."""
    if not FEISHU_WEBHOOK:
        print("FEISHU_WEBHOOK is not set. Skipping Feishu push.")
        return

    url = FEISHU_WEBHOOK
    headers = {"Content-Type": "application/json"}
    payload = {
        "msg_type": "text",
        "content": {
            "text": f"{title}\n\n{content}"
        }
    }
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        response.raise_for_status()
        print(f"Feishu push successful: {response.json()}")
    except requests.exceptions.RequestException as e:
        print(f"Error pushing to Feishu: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Feishu API response: {e.response.text}")

# --- Main Logic ---
def get_international_news():
    """Fetches international news from The News API."""
    url = "https://api.thenewsapi.com/v1/news/headlines"
    params = {
        "api_token": THENEWSAPI_KEY,
        "language": "en", # English news
        "locale": "us,gb,ca,au", # Example locales: US, Great Britain, Canada, Australia
        "limit": 5 # Get top 5 headlines
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        return data.get("data", [])
    except requests.exceptions.RequestException as e:
        print(f"Error fetching international news: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"The News API response: {e.response.text}")
        return []

def main():
    check_env_vars()

    print("Fetching international news...")
    news_items = get_international_news()

    if not news_items:
        print("No international news fetched. Exiting.")
        return

    news_report_title = f"国际时事热点 - {datetime.date.today().strftime('%Y-%m-%d')}"
    news_report_content = []

    for i, item in enumerate(news_items):
        title = item.get("title", "No Title")
        url = item.get("url", "#")
        snippet = item.get("snippet", "No snippet available.")
        news_report_content.append(f"{i+1}. {title}\n{snippet}\n链接: {url}\n")

    full_content = "\n".join(news_report_content)

    # Dual-channel distribution with isolated fault tolerance
    try:
        push_to_wechat(news_report_title, full_content)
    except Exception as e:
        print(f"Failed to push to WeChat: {e}")

    try:
        push_to_feishu(news_report_title, full_content)
    except Exception as e:
        print(f"Failed to push to Feishu: {e}")

if __name__ == "__main__":
    main()
