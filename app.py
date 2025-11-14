from flask import Flask, render_template_string, request
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time
import os
from webdriver_manager.chrome import ChromeDriverManager

app = Flask(__name__)

chrome_options = Options()
chrome_options.add_argument("--window-size=1200,800")

profile_path = os.path.join(os.getcwd(), "whatsapp_profile")
os.makedirs(profile_path, exist_ok=True)
chrome_options.add_argument(f"--user-data-dir={profile_path}")

chrome_options.binary_location = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--remote-debugging-port=9222")

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)

driver.get("https://web.whatsapp.com/")
input("Press Enter after scanning the QR code (only needed first time)…")

html_template = """
<!DOCTYPE html>
<html>
<head>
    <title>WhatsApp Number Checker</title>
</head>
<body>
    <h2> WhatsApp number Checker </h2>
    <form method="POST">
        <label>Phone Number (with country code):</label><br>
        <input type="text" name="phone" placeholder="+1234567890" required><br><br>
        <input type="submit" value="Check">
    </form>
    {% if result %}
        <p><strong>{{ result }}</strong></p>
    {% endif %}
</body>
</html>
"""

# WhatsApp Number Checker

def check_whatsapp_number(phone):

    driver.get(f"https://web.whatsapp.com/send?phone={phone}")
    time.sleep(2)  

    try:
        for _ in range(5):           
            red_banner = driver.find_elements(
                By.XPATH,
                "//span[contains(text(),'not on WhatsApp') or contains(text(),'invalid')]"
            )
            if red_banner:
                return f"{phone} - ❌ Not registered on WhatsApp"

            invalid_popup = driver.find_elements(
                By.XPATH,
                "//div[contains(@data-animate-modal-popup,'true')]"
                "[.//div[contains(text(),'invalid') or contains(text(),'not on WhatsApp')]]"
            )
            if invalid_popup:
                return f"{phone} - ❌ Not registered on WhatsApp"

            error_page = driver.find_elements(
                By.XPATH,
                "//div[contains(text(),'find') or contains(text(),'reachable') or contains(text(),'available')]"
            )
            if error_page:
                return f"{phone} - ❌ Not registered on WhatsApp"

            header = driver.find_elements(By.XPATH, "//header//span[@title]")
            if header:
                return f"{phone} - ✅ Registered on WhatsApp"

            time.sleep(1)

        return f"{phone} - ⚠ Unknown (delay detecting status)"

    except Exception as e:
        return f"Error: {e}"

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST":
        phone = request.form.get("phone").strip()
        if phone:
            result = check_whatsapp_number(phone)

    return render_template_string(html_template, result=result)

if __name__ == "__main__":
    app.run(debug=True)