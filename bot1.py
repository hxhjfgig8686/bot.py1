import requests
import time
import re
import json
import os
from bs4 import BeautifulSoup

BASE_URL = "https://www.ivasms.com"

EMAIL = "asmeralselwi103@gmail.com"
PASSWORD = "Mohammed Saeed 123"

BOT_TOKEN = "7973758315:AAGcsrLG2Ex7WHvXg_o02u7vYrAMU9bP9W8"
CHAT_ID = "-1003745034804"

COOKIE_FILE = "session.json"

session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0"})


def save_session():
    with open(COOKIE_FILE, "w") as f:
        json.dump(session.cookies.get_dict(), f)


def load_session():
    if os.path.exists(COOKIE_FILE):
        with open(COOKIE_FILE) as f:
            cookies = json.load(f)
            session.cookies.update(cookies)
            return True
    return False


def login():

    r = session.get(BASE_URL + "/login")

    token = ""
    if 'name="_token"' in r.text:
        token = r.text.split('name="_token" value="')[1].split('"')[0]

    payload = {
        "email": EMAIL,
        "password": PASSWORD,
        "_token": token
    }

    r = session.post(BASE_URL + "/login", data=payload)

    if "/portal" in r.url:
        save_session()
        return True

    return False


def fetch_sms():

    r = session.get(BASE_URL + "/portal/live/my_sms")

    soup = BeautifulSoup(r.text, "html.parser")

    messages = []

    for row in soup.find_all("tr"):

        cols = row.find_all("td")

        if len(cols) >= 2:

            number = cols[0].text.strip()
            sms = cols[1].text.strip()

            messages.append((number, sms))

    return messages


def extract_code(text):

    m = re.search(r"\d{4,6}", text)

    return m.group() if m else None


def send_telegram(text):

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    requests.post(url, data={
        "chat_id": CHAT_ID,
        "text": text
    })


print("IVASMS BOT STARTED")

if not load_session():
    login()

sent = set()

while True:

    try:

        messages = fetch_sms()

        for number, sms in messages:

            code = extract_code(sms)

            if code:

                key = number + code

                if key not in sent:

                    msg = f"OTP: {code}\nNumber: {number}"

                    send_telegram(msg)

                    sent.add(key)

    except:
        login()

    time.sleep(5)
