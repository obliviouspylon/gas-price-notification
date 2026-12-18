# Part of code from
# https://www.geeksforgeeks.org/python-web-scraping-tutorial/

import datetime
from pytz import timezone
import requests
from bs4 import BeautifulSoup
import re

URL = "https://gaswizard.ca/gas-prices/toronto/"
# Price Prediction for Saturday 19th of November 2022

def getWebsite():
    # Making a GET request
    r = requests.get(URL)
    
    # print content of request
    if ((r.status_code == 200) and (False)):
        with open("GasWizard.html","w") as f:
            f.write(r.content.decode('utf-8'))

    return (r.status_code,r.content)

def parseContent(content, city):
    soup = BeautifulSoup(content, 'html.parser')

    # --- Updated Logic for New Website Structure (Source 2) ---

    # 1. Target the main prediction card
    hero_card = soup.find('div', class_='gw-hero')
    if not hero_card:
        return ("", "", "", "")

    # 2. Extract Date (This might need further refinement based on actual live site structure)
    # For demonstration, we will return an empty string as the date logic in the old code 
    # relied on a different list structure.
    date_string = "Date TBD"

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

    # Direction logic based on new classes (already handled in step 4, but keeping for consistency)
    # If you need a specific string for "STAYS" when the badge class is gw-flat:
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

def tomrorowDate():
    today = datetime.datetime.now(timezone("EST"))
    tomorrow = today + datetime.timedelta(days=1)
    return (tomorrow.strftime(r"%b %d, %Y"))
    # Apr 1, 2024

def getPrediction():
    status, content = getWebsite()

    if status == 200:
        city = "Toronto"
        # Updated call to the modified parseContent function
        date_string, direction, amount, price = parseContent(content, city)

        tomorrow = tomrorowDate()

        # Note: The date comparison logic (tomorrow in date_string) is dependent on the 
        # parseContent function returning a usable date string from the new structure.
        if tomorrow in date_string:
            if direction == "STAYS":
                amount = 0
            else:
                # Ensure amount is clean before converting to int if necessary
                amount = re.sub(r'\D', '', amount) 
            return (True,[direction, amount, price])
        else:
            return(False,[])

        # same = True
        # if same:
        #     message = city + " - " +date_string
        #     if direction == "NOT CHANGE":
        #         message = message + "\nGas will NOT CHANGE and stay at " + price + "¢/L"
        #     else:
        #         message = message + "\nGas will " + direction + " by " + amount + "¢ to " + price + "¢/L"
        #     return message
    else:
        return((False,[]))


# def sendNotification(message, tn_username, tn_sid, tn_csrf):
#     import jsonController
#     import random
#     import time
#     import TextNow
#     numbers = jsonController.readUsers()

#     #Get message
#     data, tomorrow = jsonController.checkPrediction(readData=True)
#     tomorrowDate = datetime.datetime.strptime(tomorrow, "%Y%m%d")
#     message = ""

#     for site in data[tomorrow]:
#         direction = data[tomorrow][site]["direction"]
#         amount = str(data[tomorrow][site]["amount"])
#         price = str(data[tomorrow][site]["price"])
#         if direction == "STAYS":
#             message = message + site + ": " + direction + " at " + price + "¢/L. "
#         else:
#             message = message + site + ": " + direction + " by " + amount + " to " + price + "¢/L. "

#     if message == "":
#         message = "No prediction found for " + tomorrowDate.strftime("%b %d")
#     else:
#         message = "Gas Prediction - " + tomorrowDate.strftime("%b %d") + ". " + message
    
#     for number in numbers:
#         time.sleep(random.randint(5,15))
#         TextNow.send_sms(number, message, tn_username, tn_sid, tn_csrf)

if __name__ == "__main__":
    status, content = getWebsite()

    print(tomrorowDate())

    if status == 200:
        city = "Toronto"
        date_string, direction, amount, price = parseContent(content, city)

        same = lastCheck(date_string)

        if same:
            print(city + " - " +date_string)
            if direction == "STAYS":
                print("Gas will STAY at " + price + "¢/L")
            else:
                print("Gas will " + direction + " by " + amount + "¢ to " + price + "¢/L")
    
    print(getPrediction())