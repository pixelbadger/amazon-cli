"""Purchase module for Amazon."""

import time
from typing import Dict, List
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from config import Config

class AmazonPurchase:
    """Handles Amazon purchase operations."""

    def __init__(self, config: Config):
        self.config = config
        self.settings = config.load_config()
        self.domain = self.settings.get('amazon_domain', 'amazon.com')
        self.base_url = f'https://www.{self.domain}'

    def create_browser_context(self, browser: Browser, cookies: list) -> BrowserContext:
        """Create browser context with cookies."""
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        context.add_cookies(cookies)
        return context

    def add_items_to_cart(self, items: List[Dict], cookies: list, headless: bool = True) -> bool:
        """
        Add items from an order to cart.

        Args:
            items: List of item dictionaries with 'asin' keys
            cookies: Session cookies
            headless: Run browser in headless mode

        Returns:
            True if items added successfully
        """
        if not items:
            print("No items to add to cart.")
            return False

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = self.create_browser_context(browser, cookies)
            page = context.new_page()

            try:
                added_count = 0

                for item in items:
                    asin = item.get('asin')
                    if not asin:
                        print(f"Skipping item (no ASIN): {item.get('title', 'Unknown')}")
                        continue

                    print(f"Adding to cart: {item.get('title', asin)}")

                    # Navigate to product page
                    product_url = f'{self.base_url}/dp/{asin}'
                    page.goto(product_url, wait_until='domcontentloaded')
                    time.sleep(2)

                    # Try to click "Add to Cart" button
                    add_to_cart_selectors = [
                        '#add-to-cart-button',
                        'input[name="submit.add-to-cart"]',
                        'button:has-text("Add to Cart")',
                        '#add-to-cart-button-ubb'
                    ]

                    added = False
                    for selector in add_to_cart_selectors:
                        try:
                            page.click(selector, timeout=5000)
                            print(f"  ✓ Added to cart")
                            added = True
                            added_count += 1
                            time.sleep(2)
                            break
                        except:
                            continue

                    if not added:
                        print(f"  ✗ Could not add to cart (button not found)")

                browser.close()
                print(f"\nAdded {added_count}/{len(items)} items to cart.")
                return added_count > 0

            except Exception as e:
                print(f"Error adding items to cart: {e}")
                browser.close()
                return False

    def repurchase_order(self, order: Dict, cookies: list, headless: bool = False, confirm: bool = False) -> bool:
        """
        Re-purchase an order using "Buy It Again" functionality.

        Args:
            order: Order dictionary with 'order_number' and 'items'
            cookies: Session cookies
            headless: Run browser in headless mode
            confirm: If True, complete the purchase. If False, only add to cart.

        Returns:
            True if successful
        """
        order_number = order.get('order_number')
        if not order_number:
            print("Error: Order number not found.")
            return False

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = self.create_browser_context(browser, cookies)
            page = context.new_page()

            try:
                print(f"\nRepurchasing order #{order_number}...")

                # Navigate to order history
                page.goto(f'{self.base_url}/gp/css/order-history', wait_until='domcontentloaded')
                time.sleep(2)

                # Search for the order using order number
                # Try to find "Buy it again" button for this specific order
                buy_again_selectors = [
                    f'[data-order-id="{order_number}"] a:has-text("Buy it again")',
                    f'[data-order-id="{order_number}"] button:has-text("Buy it again")',
                    'a:has-text("Buy it again")',
                    'button:has-text("Buy it again")'
                ]

                found_buy_again = False
                for selector in buy_again_selectors:
                    try:
                        if page.locator(selector).count() > 0:
                            # Scroll element into view
                            page.locator(selector).first.scroll_into_view_if_needed()
                            time.sleep(1)
                            page.locator(selector).first.click(timeout=5000)
                            print("Clicked 'Buy it again' button")
                            found_buy_again = True
                            time.sleep(3)
                            break
                    except:
                        continue

                if not found_buy_again:
                    print("Could not find 'Buy it again' button.")
                    print("Falling back to adding individual items to cart...")
                    browser.close()

                    # Fall back to adding items individually
                    return self.add_items_to_cart(order.get('items', []), cookies, headless)

                # At this point, items should be in cart
                print("\nItems added to cart via 'Buy it again'.")

                if confirm:
                    print("\nProceeding to checkout...")
                    # Navigate to cart
                    page.goto(f'{self.base_url}/gp/cart/view.html', wait_until='domcontentloaded')
                    time.sleep(2)

                    # Click proceed to checkout
                    checkout_selectors = [
                        'input[name="proceedToRetailCheckout"]',
                        'input[name="proceedToCheckout"]',
                        'a:has-text("Proceed to checkout")',
                        '#sc-buy-box-ptc-button'
                    ]

                    for selector in checkout_selectors:
                        try:
                            page.click(selector, timeout=5000)
                            print("Navigated to checkout")
                            time.sleep(3)
                            break
                        except:
                            continue

                    print("\n⚠ CHECKOUT PAGE REACHED")
                    print("Please complete the purchase manually in the browser.")
                    print("This script will not automatically complete the purchase for safety.")

                    if not headless:
                        input("\nPress Enter when done...")
                else:
                    print("\nItems are in your cart. Visit Amazon to complete the purchase.")
                    print(f"Cart URL: {self.base_url}/gp/cart/view.html")

                browser.close()
                return True

            except Exception as e:
                print(f"Error during repurchase: {e}")
                browser.close()
                return False
