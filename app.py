import time
from flask import Flask, render_template, request, jsonify
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

app = Flask(__name__)

def verify_gmail(email):
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    
    # Render-এর লিনাক্স সিস্টেমের ক্রোম ব্রাউজার পাথ
    chrome_options.binary_location = "/usr/bin/chromium-browser"
    
    # Render-এর লিনাক্স সিস্টেমে ইনস্টল হওয়া ক্রোমড্রাইভারের সুনির্দিষ্ট পাথ (এটিই সমাধান করবে)
    service = Service(executable_path="/usr/bin/chromedriver")
    
    # ড্রাইভার সার্ভিস সহ ব্রাউজার স্টার্ট করা
    driver = webdriver.Chrome(service=service, options=chrome_options)
    wait = WebDriverWait(driver, 10)
    
    try:
        driver.get("https://accounts.google.com/signin")
        
        email_field = wait.until(EC.presence_of_element_located((By.NAME, "identifier")))
        email_field.clear()
        email_field.send_keys(email)
        
        next_button = driver.find_element(By.ID, "identifierNext")
        next_button.click()
        
        time.sleep(2)
        page_source = driver.page_source
        
        if "Could not find your Google Account" in page_source or "Couldn't find your Google Account" in page_source:
            status = "NOT_FOUND"
            message = "এই নামে কোনো জিমেইল তৈরি করা হয়নি।"
        elif "Enter your password" in page_source or "password" in driver.current_url.lower():
            status = "FOUND"
            message = "এই জিমেইল অ্যাকাউন্টটি তৈরি করা আছে।"
        else:
            status = "UNKNOWN"
            message = "গুগল অতিরিক্ত ভেরিফিকেশন বা ক্যাপচা প্রম্পট দেখাচ্ছে।"
            
    except Exception as e:
        status = "ERROR"
        message = str(e)[:50]
    finally:
        driver.quit()
        
    return {"email": email, "status": status, "message": message}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/check', methods=['POST'])
def check_email():
    data = request.get_json()
    email = data.get('email', '').strip()
    
    if not email or "@gmail.com" not in email:
        return jsonify({"status": "ERROR", "message": "অনুগ্রহ করে একটি সঠিক জিমেইল এড্রেস দিন।"}), 400
    
    result = verify_gmail(email)
    return jsonify(result)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
