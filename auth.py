"""Authentication module for Amazon."""

import time
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from config import Config

class AmazonAuth:
    """Handles Amazon authentication."""

    def __init__(self, config: Config):
        self.config = config
        self.settings = config.load_config()
        self.domain = self.settings.get('amazon_domain', 'amazon.com')
        self.base_url = f'https://www.{self.domain}'

    def create_browser_context(self, browser: Browser, cookies: list = None) -> BrowserContext:
        """Create browser context with optional cookies."""
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        if cookies:
            context.add_cookies(cookies)

        return context

    def is_logged_in(self, page: Page) -> bool:
        """Check if user is logged in."""
        try:
            # Check for account menu or user name
            page.wait_for_selector('#nav-link-accountList', timeout=5000)

            # Navigate to orders page to verify session is valid
            page.goto(f'{self.base_url}/gp/css/order-history', wait_until='domcontentloaded')
            time.sleep(2)

            # Check if we're on the login page or orders page
            current_url = page.url
            if 'signin' in current_url or 'login' in current_url:
                return False

            # Check for orders page elements
            if page.locator('h1:has-text("Your Orders")').count() > 0 or \
               page.locator('.order-card').count() > 0 or \
               page.locator('[data-test-id="order-card"]').count() > 0:
                return True

            return False
        except Exception as e:
            print(f"Error checking login status: {e}")
            return False

    def login(self, email: str, password: str, headless: bool = True) -> tuple[bool, list]:
        """
        Authenticate with Amazon.

        Returns:
            Tuple of (success: bool, cookies: list)
        """
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = self.create_browser_context(browser)
            page = context.new_page()

            try:
                print(f"Navigating to {self.base_url}...")
                page.goto(self.base_url, wait_until='domcontentloaded')
                time.sleep(2)

                # Click sign in
                print("Looking for sign-in button...")
                signin_selectors = [
                    '#nav-link-accountList',
                    'a:has-text("Sign in")',
                    'a[data-nav-role="signin"]'
                ]

                for selector in signin_selectors:
                    try:
                        page.click(selector, timeout=5000)
                        break
                    except:
                        continue

                time.sleep(2)

                # Enter email
                print("Entering email...")
                email_selectors = ['#ap_email', 'input[name="email"]', 'input[type="email"]']
                for selector in email_selectors:
                    try:
                        page.fill(selector, email, timeout=5000)
                        break
                    except:
                        continue

                # Click continue
                try:
                    page.click('#continue', timeout=5000)
                except:
                    try:
                        page.click('input[type="submit"]', timeout=5000)
                    except:
                        pass

                time.sleep(2)

                # Enter password
                print("Entering password...")
                password_selectors = ['#ap_password', 'input[name="password"]', 'input[type="password"]']
                for selector in password_selectors:
                    try:
                        page.fill(selector, password, timeout=5000)
                        break
                    except:
                        continue

                # Click sign in
                try:
                    page.click('#signInSubmit', timeout=5000)
                except:
                    try:
                        page.click('input[type="submit"]', timeout=5000)
                    except:
                        pass

                time.sleep(3)

                # Check for 2FA
                if page.locator('input[name="otpCode"]').count() > 0 or \
                   page.locator('input[name="code"]').count() > 0:
                    print("\n2FA/OTP required!")
                    print("Please check your email/phone for the verification code.")

                    # Wait for user to enter OTP manually (non-headless mode)
                    if not headless:
                        print("Please complete 2FA in the browser window...")
                        # Wait for navigation away from OTP page
                        page.wait_for_url(lambda url: 'signin' not in url and 'ap/mfa' not in url, timeout=120000)
                    else:
                        print("ERROR: 2FA detected but running in headless mode.")
                        print("Please run with --no-headless flag for 2FA support.")
                        return False, []

                time.sleep(2)

                # Verify login
                if self.is_logged_in(page):
                    print("Login successful!")
                    cookies = context.cookies()
                    browser.close()
                    return True, cookies
                else:
                    print("Login failed. Please check credentials.")
                    browser.close()
                    return False, []

            except Exception as e:
                print(f"Error during login: {e}")
                browser.close()
                return False, []

    def verify_session(self, cookies: list, headless: bool = True) -> bool:
        """Verify if saved session is still valid."""
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = self.create_browser_context(browser, cookies)
            page = context.new_page()

            try:
                page.goto(self.base_url, wait_until='domcontentloaded')
                time.sleep(2)

                is_valid = self.is_logged_in(page)
                browser.close()
                return is_valid
            except Exception as e:
                print(f"Error verifying session: {e}")
                browser.close()
                return False
