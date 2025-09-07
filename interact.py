from playwright.sync_api import sync_playwright
import time

def interact_with_website(url: str):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # Set headless=False to see the browser
        page = browser.new_page()
        
        # Navigate to the URL
        print("Navigating to the website...")
        page.goto(url)
        
        # Wait for product listings to load (handles both Amazon and Flipkart)
        print("Waiting for products to load...")
        try:
            # Amazon selectors
            page.wait_for_selector('div[data-component-type="s-search-result"], div[data-asin]', timeout=10000)
            products = page.query_selector_all('div[data-component-type="s-search-result"], div[data-asin]')
            
            if not products:
                # Flipkart selectors
                page.wait_for_selector('div[data-id], ._1AtVbE, ._4rR01T', timeout=5000)
                products = page.query_selector_all('div[data-id], ._1AtVbE')
        except Exception as e:
            print(f"Error waiting for products: {e}")
            products = []
        
        if products:
            print(f"\nFound {len(products)} products")
            
            # Click on the first product
            print("Selecting the first product...")
            try:
                # Try to click the product title/link first
                product_link = products[0].query_selector('a[href*="/dp/"], a[href*="/product/"]')
                if product_link:
                    product_link.click()
                else:
                    # If no specific link found, click the product container
                    products[0].click()
                
                # Wait for the product page to load
                time.sleep(3)
                
                # Get product details
                title = page.query_selector('span#productTitle, .B_NuCI')  # Works for both Amazon and Flipkart
                if title:
                    print(f"\nSelected Product: {title.text_content().strip()}")
                
                # Get price if available
                price = page.query_selector('.a-price-whole, ._30jeq3')  # Works for both Amazon and Flipkart
                if price:
                    print(f"Price: {price.text_content().strip()}")
                
                # Keep the browser open for a while to see the result
                time.sleep(10)
                
            except Exception as e:
                print(f"Error selecting product: {e}")
        else:
            print("No products found on the page")
        
        # Close the browser
        browser.close()

if __name__ == "__main__":
    url = input("Enter the website URL (Amazon/Flipkart product search page): ")
    interact_with_website(url)
