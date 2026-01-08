# Amazon CLI

A command-line interface for managing your Amazon orders. Authenticate, list recent orders, and easily repurchase items from previous orders.

## Features

- Secure authentication with Amazon account
- Session persistence (login once, use multiple times)
- List recent orders with details
- Re-purchase entire orders with "Buy It Again" functionality
- Support for 2FA/OTP authentication
- Interactive and command-line modes
- Credential storage in system keyring

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Install Playwright browsers:
```bash
playwright install chromium
```

## Usage

### Interactive Mode (Recommended for first-time users)

The easiest way to use the CLI is with interactive mode:

```bash
python amazon_cli.py interactive
```

This will guide you through:
1. Login (if needed)
2. Viewing your recent orders
3. Selecting and repurchasing an order

### Individual Commands

#### Login

```bash
# Login with prompts
python amazon_cli.py login

# Login and save credentials
python amazon_cli.py login --save

# Login with visible browser (for 2FA)
python amazon_cli.py login --no-headless
```

#### List Orders

```bash
# List all recent orders
python amazon_cli.py list-orders

# List orders from specific year
python amazon_cli.py list-orders --year 2024

# Show browser window
python amazon_cli.py list-orders --no-headless
```

#### Repurchase Order

```bash
# Repurchase an order (adds to cart)
python amazon_cli.py repurchase

# Repurchase and navigate to checkout
python amazon_cli.py repurchase --confirm

# Filter by year
python amazon_cli.py repurchase --year 2024

# Show browser window
python amazon_cli.py repurchase --no-headless
```

#### Logout

```bash
# Clear session and credentials
python amazon_cli.py logout
```

### Command Options

- `--no-headless`: Show the browser window (useful for debugging or 2FA)
- `--save`: Save credentials securely in system keyring
- `--year YYYY`: Filter orders by year
- `--confirm`: Navigate to checkout page during repurchase

## How It Works

### Authentication

The CLI uses Playwright to automate browser interactions with Amazon. On first login:

1. Opens Amazon in a browser
2. Enters your credentials
3. Handles 2FA if required (in non-headless mode)
4. Saves session cookies for future use

Sessions are stored locally and validated before each operation.

### Order Listing

The CLI navigates to your Amazon order history and parses:
- Order numbers
- Order dates
- Total prices
- Item names and details

### Repurchasing

Two methods are used:
1. **"Buy It Again" button**: Fastest method, adds all items from an order at once
2. **Individual item addition**: Fallback method if "Buy It Again" is unavailable

**Important**: For safety, the CLI does NOT automatically complete purchases. It will:
- Add items to your cart, OR
- Navigate to checkout (with `--confirm` flag)

You must manually complete the purchase on Amazon.

## Configuration

Configuration is stored in `~/.amazon_cli/`:
- `config.json`: Settings (domain, headless mode, timeout)
- `session.json`: Session cookies
- Credentials: Stored in system keyring (if saved)

### Changing Amazon Domain

Edit `~/.amazon_cli/config.json`:

```json
{
  "amazon_domain": "amazon.co.uk",
  "headless": true,
  "timeout": 30000
}
```

Supported domains: amazon.com, amazon.co.uk, amazon.ca, amazon.de, etc.

## Troubleshooting

### "Session expired" error

Your session cookies have expired. Login again:
```bash
python amazon_cli.py login
```

### 2FA/OTP required

Use the `--no-headless` flag to see the browser and complete 2FA:
```bash
python amazon_cli.py login --no-headless
```

### "Could not find Buy It Again button"

The CLI will automatically fall back to adding individual items to your cart.

### Items not added to cart

Some items may be:
- Out of stock
- No longer available
- Restricted in your region

The CLI will skip these and add available items.

### Browser not found

Install Playwright browsers:
```bash
playwright install chromium
```

## Security

- Credentials are stored in your system's secure keyring (optional)
- Session cookies are stored locally in `~/.amazon_cli/`
- The CLI never stores your password in plain text
- All browser automation is done locally on your machine
- No data is sent to third parties

## Limitations

- Amazon may update their website layout, which could break selectors
- Some items cannot be repurchased programmatically
- The CLI cannot bypass Amazon's anti-bot measures indefinitely
- Captchas may appear and require manual intervention
- Purchase completion must be done manually for safety

## Project Structure

```
amazon/
├── amazon_cli.py      # Main CLI interface
├── auth.py            # Authentication module
├── orders.py          # Order listing module
├── purchase.py        # Re-purchase module
├── config.py          # Configuration management
├── requirements.txt   # Python dependencies
├── README.md          # This file
└── claude.md          # Architecture documentation
```

## Development

### Architecture

See `claude.md` for detailed architecture documentation.

### Adding Features

The modular design makes it easy to add features:
- New commands: Add to `amazon_cli.py`
- New Amazon operations: Create new modules similar to `orders.py`
- Configuration: Update `config.py`

## Legal & Disclaimer

This tool is for personal use only. By using this tool, you agree to:
- Comply with Amazon's Terms of Service
- Use the tool only for your own account
- Not use it for commercial purposes or automation at scale

The authors are not responsible for:
- Account suspension or termination
- Unintended purchases
- Any damages resulting from use of this tool

Use at your own risk.

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## Support

For issues or questions:
- Check the troubleshooting section above
- Review `claude.md` for architecture details
- Open an issue on the project repository

---

**Made with Claude Code** - An experiment in CLI automation
