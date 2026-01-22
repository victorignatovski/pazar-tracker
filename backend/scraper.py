# backend/scraper.py
from playwright.sync_api import sync_playwright
import time
import random

def search_pazaruvaj(query: str):
    print(f"👀 Robot starting search for '{query}'...")
    results = []
    
    with sync_playwright() as p:
        # Launch visible browser so you can verify it works
        browser = p.chromium.launch(headless=False, args=["--disable-blink-features=AutomationControlled"])
        
        # Create a "Real Person" profile
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            locale="bg-BG"
        )
        page = context.new_page()
        
        try:
            # 1. Go to Home Page
            print("1. Going to home page...")
            page.goto("https://www.pazaruvaj.com/", timeout=30000)
            
            # 2. Handle Cookies (Quick check)
            try:
                page.get_by_role("button", name="Приемам").click(timeout=2000)
            except:
                pass

            # 3. Find Search Bar & Type
            print("2. Typing search...")
            try:
                # Try finding by the placeholder text "Какво търсите?"
                page.get_by_placeholder("Какво търсите?").fill(query)
            except:
                # Backup: Try finding by the standard search input name
                page.locator('input[name="st"]').fill(query)
            
            # Press Enter
            page.keyboard.press("Enter")
            
            # 4. Wait for Results (The Robust Way)
            print("3. Waiting for results...")
            # We wait for the URL to change implies the search happened
            page.wait_for_url("**/s/?q=**", timeout=10000)
            
            # Wait for ANY item title to appear (Generic check)
            page.wait_for_selector('.name, h2, .product-box', timeout=10000)

            # 5. Extract Data
            # We grab all boxes that look like products
            items = page.query_selector_all('.product-box-container')
            
            # Fallback: If containers are missing, just grab links
            if not items:
                items = page.query_selector_all('.name')

            print(f"✅ Found {len(items)} items. Parsing top 3...")

            for item in items[:3]:
                try:
                    # Logic: If it's a box, search inside. If it's a link, use it directly.
                    if "product-box" in str(item.get_attribute("class")):
                        name_el = item.query_selector('.name')
                        price_el = item.query_selector('.price')
                    else:
                        name_el = item
                        # Go up 3 levels to find the price container
                        price_el = item.query_selector('xpath=../../..//div[contains(@class, "price")]')

                    if not name_el or not price_el:
                        continue

                    name = name_el.inner_text().strip()
                    link = name_el.get_attribute('href')
                    price_text = price_el.inner_text().strip()
                    
                    # Clean Price: "1 400,00 лв" -> 1400.0
                    clean_price = price_text.replace('лв', '').replace(' ', '').replace(',', '.').replace('от', '').strip()
                    
                    print(f"💰 Found: {name} - {clean_price}")
                    
                    results.append({
                        "name": name,
                        "price": float(clean_price),
                        "url": link
                    })
                except:
                    continue

        except Exception as e:
            print(f"❌ Error: {e}")
            
        finally:
            browser.close()
        
    return results