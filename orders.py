"""Orders module for Amazon."""

import time
from typing import List, Dict
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from bs4 import BeautifulSoup
from config import Config

class AmazonOrders:
    """Handles Amazon order operations."""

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

    def parse_order_card(self, card_html: str) -> Dict:
        """Parse individual order card HTML."""
        soup = BeautifulSoup(card_html, 'lxml')
        order = {}

        # Extract order number
        order_number_elem = soup.find('span', text='Order #')
        if order_number_elem:
            order['order_number'] = order_number_elem.find_next('bdi').text.strip()
        else:
            # Alternative selectors
            order_number_elem = soup.find('bdi', class_='a-text-bold')
            if order_number_elem:
                order['order_number'] = order_number_elem.text.strip()
            else:
                order['order_number'] = 'Unknown'

        # Extract order date
        date_elem = soup.find('span', class_='a-size-base a-color-secondary')
        if date_elem:
            order['date'] = date_elem.text.strip().replace('Order placed', '').strip()
        else:
            order['date'] = 'Unknown'

        # Extract total
        total_elem = soup.find('span', text='Total')
        if total_elem:
            order['total'] = total_elem.find_next('span').text.strip()
        else:
            order['total'] = 'Unknown'

        # Extract items
        order['items'] = []
        item_links = soup.find_all('a', class_='a-link-normal', href=True)
        for link in item_links:
            if '/dp/' in link.get('href', ''):
                title_elem = link.find('img')
                if title_elem and title_elem.get('alt'):
                    item_title = title_elem.get('alt').strip()
                    if item_title and len(item_title) > 5:
                        order['items'].append({
                            'title': item_title,
                            'asin': link['href'].split('/dp/')[1].split('/')[0] if '/dp/' in link['href'] else None
                        })

        # If no items found via image alt text, try product titles
        if not order['items']:
            product_titles = soup.find_all('div', class_='a-fixed-left-grid-col a-col-right')
            for title_div in product_titles:
                title_link = title_div.find('a', class_='a-link-normal')
                if title_link:
                    order['items'].append({
                        'title': title_link.text.strip(),
                        'asin': None
                    })

        return order

    def get_recent_orders(self, cookies: list, headless: bool = True, year: str = None) -> List[Dict]:
        """
        Fetch recent orders from Amazon.

        Args:
            cookies: Session cookies
            headless: Run browser in headless mode
            year: Optional year filter (e.g., '2024')

        Returns:
            List of order dictionaries
        """
        orders = []

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = self.create_browser_context(browser, cookies)
            page = context.new_page()

            try:
                # Navigate to orders page
                print("Fetching orders...")
                orders_url = f'{self.base_url}/gp/css/order-history'
                if year:
                    orders_url += f'?orderFilter=year-{year}'

                page.goto(orders_url, wait_until='domcontentloaded')
                time.sleep(3)

                # Scroll to load more orders
                for _ in range(3):
                    page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                    time.sleep(1)

                # Get page content
                content = page.content()
                soup = BeautifulSoup(content, 'lxml')

                # Find order cards - try multiple selectors
                order_cards = soup.find_all('div', class_='order-card')
                if not order_cards:
                    order_cards = soup.find_all('div', {'data-order-id': True})
                if not order_cards:
                    order_cards = soup.find_all('div', class_='a-box-group a-spacing-base order')

                print(f"Found {len(order_cards)} order(s)")

                for card in order_cards:
                    order = self.parse_order_card(str(card))
                    if order.get('order_number') and order['order_number'] != 'Unknown':
                        orders.append(order)

                browser.close()
                return orders

            except Exception as e:
                print(f"Error fetching orders: {e}")
                browser.close()
                return []

    def format_orders_display(self, orders: List[Dict]) -> str:
        """Format orders for CLI display."""
        if not orders:
            return "No orders found."

        output = []
        output.append("\n" + "="*80)
        output.append("YOUR RECENT ORDERS")
        output.append("="*80 + "\n")

        for idx, order in enumerate(orders, 1):
            output.append(f"[{idx}] Order #{order.get('order_number', 'N/A')}")
            output.append(f"    Date: {order.get('date', 'N/A')}")
            output.append(f"    Total: {order.get('total', 'N/A')}")
            output.append(f"    Items ({len(order.get('items', []))}):")

            for item in order.get('items', [])[:5]:  # Show first 5 items
                title = item['title']
                if len(title) > 70:
                    title = title[:67] + "..."
                output.append(f"      - {title}")

            if len(order.get('items', [])) > 5:
                output.append(f"      ... and {len(order['items']) - 5} more item(s)")

            output.append("")

        output.append("="*80)

        return "\n".join(output)
