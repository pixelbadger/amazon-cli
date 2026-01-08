# Amazon Order Management CLI

## High-Level Overview

This project implements a command-line interface for managing Amazon orders, specifically enabling:
1. Authentication with Amazon account
2. Listing recent orders
3. Re-purchasing items from previous orders

## Architecture

### Components

1. **Authentication Module** (`auth.py`)
   - Handles Amazon login via browser automation
   - Manages session cookies and credentials
   - Supports 2FA/OTP if required
   - Stores session data securely for reuse

2. **Orders Module** (`orders.py`)
   - Fetches recent order history
   - Parses order details (items, dates, prices)
   - Formats order data for CLI display

3. **Purchase Module** (`purchase.py`)
   - Adds items to cart from previous orders
   - Navigates checkout flow
   - Handles "Buy It Again" functionality

4. **CLI Interface** (`amazon_cli.py`)
   - Main entry point
   - Interactive command-line interface
   - Command handling and user interaction

### Technology Stack

- **Language**: Python 3.x
- **Browser Automation**: Playwright (headless browser support)
  - More modern than Selenium
  - Better async support
  - Built-in wait mechanisms
- **CLI Framework**: Click or argparse
- **Data Storage**: JSON for session/config
- **Security**: Environment variables or keyring for credentials

### Workflow

```
1. User runs CLI → amazon_cli.py
2. Check for existing session
   ├─ Valid session exists → Skip to step 4
   └─ No valid session → Proceed to step 3
3. Authentication
   ├─ Prompt for credentials
   ├─ Launch browser automation
   ├─ Handle login + 2FA
   └─ Save session cookies
4. List recent orders
   ├─ Navigate to orders page
   ├─ Scrape order data
   └─ Display formatted list
5. User selects order to repurchase
6. Re-purchase flow
   ├─ Click "Buy It Again" or add items to cart
   ├─ Navigate checkout
   └─ Confirm purchase
```

### Security Considerations

- Store credentials in system keyring or encrypted config
- Use headless mode for automation (can toggle for debugging)
- Respect rate limits and add delays to avoid detection
- Clear sensitive data from logs
- Session timeout handling

### Challenges & Solutions

**Challenge**: Amazon's anti-bot detection
**Solution**: Use Playwright with stealth plugins, realistic delays, human-like interactions

**Challenge**: Page layout changes
**Solution**: Use multiple selectors (CSS, XPath, text-based) with fallbacks

**Challenge**: 2FA/Captcha
**Solution**: Interactive mode for user intervention, session persistence to minimize re-auth

**Challenge**: Different regional Amazon sites
**Solution**: Configurable base URL (amazon.com, amazon.co.uk, etc.)

## Future Enhancements

- Price tracking and alerts
- Order filtering (date range, price, status)
- Bulk re-ordering
- Order export (CSV/JSON)
- Wish list management
