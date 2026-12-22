# Part of code from
# https://www.geeksforgeeks.org/python-web-scraping-tutorial/

import datetime
from pytz import timezone
import requests
from bs4 import BeautifulSoup
import re

# Price Prediction for Saturday 19th of November 2022

def getWebsite(website_url):
    # Making a GET request
    r = requests.get(website_url)
    
    # print content of request
    if ((r.status_code == 200) and (False)):
        with open("GasWizard.html","w") as f:
            f.write(r.content.decode('utf-8'))

    return (r.status_code,r.content)

def verifyTomorrowDate(hero_text: str, target_date_str: str) -> bool:
    """
    Checks if tomorrow's date is present in hero_card text, supporting both
    abbreviated ("Dec 23, 2026") and full ("December 23, 2026") month names,
    with or without leading zeros on the day (e.g., "Dec 5, 2026" vs "Dec 05, 2026").
    """
    tomorrow_dt = datetime.datetime.strptime(target_date_str, "%b %d, %Y")
    day_no_pad = str(tomorrow_dt.day)
    year_str = str(tomorrow_dt.year)

    short_month = tomorrow_dt.strftime("%b")  # e.g., "Dec"
    full_month = tomorrow_dt.strftime("%B")   # e.g., "December"

    normalized_text = re.sub(r"\s+", " ", hero_text)

    patterns = [
        rf"\b{short_month}\s+0?{int(day_no_pad)},\s+{year_str}\b",
        rf"\b{full_month}\s+0?{int(day_no_pad)},\s+{year_str}\b",
    ]
    return any(re.search(pat, normalized_text, flags=re.IGNORECASE) for pat in patterns)

def parseAffordableEnergyContent(content, city):
    soup = BeautifulSoup(content, 'html.parser')
    date_string = tomorrowDate()

    # 1. Find the card whose <h3> heading matches tomorrow's date
    target_card = None
    for heading in soup.find_all('h3'):
        if verifyTomorrowDate(heading.get_text(" ", strip=True), date_string):
            target_card = heading.parent
            break

    if not target_card:
        return ("", "", "", "")

    # 2. Find the "Regular" column inside that day's card
    regular_label = target_card.find('span', string=re.compile(r'^\s*Regular\s*$', re.IGNORECASE))
    if not regular_label:
        return ("", "", "", "")

    regular_block = regular_label.parent
    price_container = regular_block.find('div')
    if not price_container:
        return ("", "", "", "")

    spans = price_container.find_all('span')
    if not spans:
        return ("", "", "", "")

    # 3. Extract Price (e.g., "150.9")
    price_match = re.search(r'(\d+\.\d+)', spans[0].get_text(strip=True))
    if not price_match:
        return ("", "", "", "")
    final_price = price_match.group(1)

    # 4. Extract Direction and Change Amount (e.g., "↑ 1.0", "↓ 2.0", or "(n/c)")
    direction = "STAYS"
    amount = "0"
    if len(spans) > 1:
        change_text = spans[1].get_text(" ", strip=True)
        if '↑' in change_text or '▲' in change_text:
            direction = "UP"
            amount = re.sub(r'[^\d\.]', '', change_text)
        elif '↓' in change_text or '▼' in change_text:
            direction = "DOWN"
            amount = re.sub(r'[^\d\.]', '', change_text)
        elif 'n/c' in change_text.lower():
            direction = "STAYS"
            amount = "0"

    return (date_string, direction, amount, final_price)

def parseGasWizardContent(content, city):
    soup = BeautifulSoup(content, 'html.parser')

    # 1. Target the main prediction card
    hero_card = soup.find('div', class_='gw-hero')
    if not hero_card:
        return ("", "", "", "")

    # 2. Verify tomorrow's date is present in the hero card
    date_string = tomorrowDate()
    hero_text = hero_card.get_text(" ", strip=True)
    if not verifyTomorrowDate(hero_text, date_string):
        return ("", "", "", "")

    # 3. Extract Price (Regular Gas) from the main value div
    price_element = hero_card.find('div', class_='gw-main')
    final_price = ""
    if price_element:
        # Extract the numerical part from the text (e.g., "148.9")
        price_text = price_element.text
        final_price = re.search(r'(\d+\.\d+)', price_text).group(1)

    # 4. Extract Direction and Change Amount from the badge
    badge = hero_card.find('span', class_='gw-badge')
    direction = ""
    amount = ""
    if badge:
        change_class = badge['class']
        
        # Determine Direction
        if 'gw-up' in change_class:
            direction = 'UP'
        elif 'gw-down' in change_class:
            direction = 'DOWN'
        elif 'gw-flat' in change_class:
            direction = 'STAYS'
        
        # Extract Amount (e.g., "+5.0¢" from "↑ +5.0¢")
        change_text = badge.text
        # Regex to find numbers that are not followed by '¢' or are preceded by a sign
        amount = re.sub(r'[^\d\+\-\.]', '', change_text).strip()


    if not final_price:
        return ("", "", "", "")

    if direction == "STAYS":
        amount = "0"


    # The original function signature was: return (date_string, direction, amount, final_price)
    return (date_string, direction, amount, final_price)

def lastCheck(date_string):
    try:
        with open("lastCheck.txt","r") as f:
            content = f.read()
    except:
        return (True)
    
    if content != date_string:
        with open("lastCheck.txt","w") as f:
            f.write(date_string)
        return (True)
    else:
        return (False)

def ord(n):
    return str(n)+("th" if 4<=n%100<=20 else {1:"st",2:"nd",3:"rd"}.get(n%10, "th"))

def tomorrowDate():
    toronto_tz = timezone("America/Toronto")
    now_toronto = datetime.datetime.now(toronto_tz)
    tomorrow = now_toronto + datetime.timedelta(days=1)
    return (tomorrow.strftime(r"%b %d, %Y"))
    # Apr 1, 2024

def getPrediction():
    city = "Toronto"
    tomorrow = tomorrowDate()

    # Check Affordable Energy first, then fall back to Gas Wizard
    sources = [
        ("https://www.affordableenergy.ca/gas-prices/toronto/", parseAffordableEnergyContent),
        ("https://gaswizard.ca/gas-prices/toronto/", parseGasWizardContent),
    ]

    for url, parser in sources:
        try:
            status, content = getWebsite(url)
        except requests.RequestException:
            continue

        if status == 200:
            date_string, direction, amount, price = parser(content, city)
            if tomorrow in date_string and price:
                if direction == "STAYS":
                    amount = 0
                else:
                    # Keep decimals if present (e.g., "1.0")
                    amount = re.sub(r'[^\d\.]', '', amount)
                return (True, [direction, amount, price])

    return (False, [])

if __name__ == "__main__":
    # URL = "https://gaswizard.ca/gas-prices/toronto/"
    # status, content = getWebsite(URL)

    # print(tomorrowDate())

    # if status == 200:
    #     city = "Toronto"
    #     date_string, direction, amount, price = parseGasWizardContent(content, city)

    #     same = lastCheck(date_string)

    #     if same:
    #         print(city + " - " +date_string)
    #         if direction == "STAYS":
    #             print("Gas will STAY at " + price + "¢/L")
    #         else:
    #             print("Gas will " + direction + " by " + amount + "¢ to " + price + "¢/L")
    
    print(getPrediction())