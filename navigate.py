from playwright.sync_api import sync_playwright
import time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    # 1. Open Google
    page.goto("https://www.google.com")

    # Accept cookies if the popup appears (optional)
    try:
        page.click("text=Accept all", timeout=3000)
    except:
        pass  # If not found, continue

    # 2. Search for the site
    search_query = "OpenAI site"
    page.fill("input[name='q']", search_query)
    page.keyboard.press("Enter")

    # 3. Wait and click the first search result
    page.wait_for_selector("h3")
    page.click("h3")  # Clicks the first result's title

    # Optional: wait for the site to load
    page.wait_for_load_state("networkidle")

    # 4. Once on the site, search for a query inside the site
    # (Adjust this depending on the site's internal search feature)

    # Example: find a search input and type a query
    try:
        page.fill("input[type='search']", "AI research")
        page.keyboard.press("Enter")
    except:
        print("No internal search found or selector needs to be adjusted.")

    # Optional: wait and extract some text
    time.sleep(3)  # Give time for results to load
    print(page.title())

    browser.close()
