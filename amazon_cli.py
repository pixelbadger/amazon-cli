#!/usr/bin/env python3
"""
Amazon CLI - Command-line interface for Amazon order management.

Features:
- Authenticate with Amazon account
- List recent orders
- Re-purchase items from previous orders
"""

import sys
import click
from config import Config
from auth import AmazonAuth
from orders import AmazonOrders
from purchase import AmazonPurchase

def get_user_choice(prompt: str, max_choice: int) -> int:
    """Get valid numeric choice from user."""
    while True:
        try:
            choice = input(prompt)
            choice_num = int(choice)
            if 1 <= choice_num <= max_choice:
                return choice_num
            else:
                print(f"Please enter a number between 1 and {max_choice}.")
        except ValueError:
            print("Please enter a valid number.")
        except KeyboardInterrupt:
            print("\n\nCancelled.")
            sys.exit(0)

@click.group()
def cli():
    """Amazon CLI - Manage your Amazon orders from the command line."""
    pass

@cli.command()
@click.option('--email', prompt='Amazon email', help='Your Amazon account email')
@click.option('--password', prompt='Amazon password', hide_input=True, help='Your Amazon account password')
@click.option('--save', is_flag=True, help='Save credentials securely')
@click.option('--no-headless', is_flag=True, help='Show browser window (useful for 2FA)')
def login(email, password, save, no_headless):
    """Authenticate with Amazon."""
    config = Config()
    auth = AmazonAuth(config)

    headless = not no_headless

    click.echo("Logging in to Amazon...")
    success, cookies = auth.login(email, password, headless=headless)

    if success:
        config.save_session(cookies)
        if save:
            config.save_credentials(email, password)
            click.echo("Credentials saved securely.")
        click.echo("✓ Login successful! Session saved.")
    else:
        click.echo("✗ Login failed. Please check your credentials.")
        sys.exit(1)

@cli.command()
def logout():
    """Clear saved session and credentials."""
    config = Config()
    config.clear_session()
    config.clear_credentials()
    click.echo("✓ Logged out successfully. Session and credentials cleared.")

@cli.command()
@click.option('--year', help='Filter by year (e.g., 2024)')
@click.option('--no-headless', is_flag=True, help='Show browser window')
def list_orders(year, no_headless):
    """List recent orders."""
    config = Config()
    session = config.load_session()

    if not session:
        click.echo("✗ No active session. Please login first using: amazon_cli.py login")
        sys.exit(1)

    cookies = session.get('cookies', [])
    headless = not no_headless

    # Verify session is still valid
    auth = AmazonAuth(config)
    if not auth.verify_session(cookies, headless=headless):
        click.echo("✗ Session expired. Please login again.")
        sys.exit(1)

    orders_manager = AmazonOrders(config)
    orders = orders_manager.get_recent_orders(cookies, headless=headless, year=year)

    if orders:
        display = orders_manager.format_orders_display(orders)
        click.echo(display)
    else:
        click.echo("No orders found.")

@cli.command()
@click.option('--year', help='Filter by year (e.g., 2024)')
@click.option('--no-headless', is_flag=True, help='Show browser window')
@click.option('--confirm', is_flag=True, help='Navigate to checkout (manual completion required)')
def repurchase(year, no_headless, confirm):
    """Re-purchase an order."""
    config = Config()
    session = config.load_session()

    if not session:
        click.echo("✗ No active session. Please login first using: amazon_cli.py login")
        sys.exit(1)

    cookies = session.get('cookies', [])
    headless = not no_headless

    # Verify session
    auth = AmazonAuth(config)
    if not auth.verify_session(cookies, headless=headless):
        click.echo("✗ Session expired. Please login again.")
        sys.exit(1)

    # Get orders
    orders_manager = AmazonOrders(config)
    click.echo("Fetching your orders...")
    orders = orders_manager.get_recent_orders(cookies, headless=headless, year=year)

    if not orders:
        click.echo("No orders found.")
        sys.exit(0)

    # Display orders
    display = orders_manager.format_orders_display(orders)
    click.echo(display)

    # Get user choice
    try:
        choice = get_user_choice(f"\nSelect an order to repurchase (1-{len(orders)}) or 0 to cancel: ", len(orders))
        if choice == 0:
            click.echo("Cancelled.")
            sys.exit(0)

        selected_order = orders[choice - 1]

        # Confirm repurchase
        click.echo(f"\nYou selected Order #{selected_order['order_number']}")
        click.echo(f"Items: {len(selected_order.get('items', []))}")
        click.echo(f"Original Total: {selected_order.get('total', 'N/A')}")

        if not click.confirm('\nProceed with repurchase?'):
            click.echo("Cancelled.")
            sys.exit(0)

        # Perform repurchase
        purchase_manager = AmazonPurchase(config)
        success = purchase_manager.repurchase_order(
            selected_order,
            cookies,
            headless=headless,
            confirm=confirm
        )

        if success:
            click.echo("\n✓ Repurchase operation completed successfully!")
        else:
            click.echo("\n✗ Repurchase operation failed.")
            sys.exit(1)

    except KeyboardInterrupt:
        click.echo("\n\nCancelled.")
        sys.exit(0)

@cli.command()
def interactive():
    """Interactive mode - full workflow."""
    config = Config()
    session = config.load_session()

    click.echo("=" * 80)
    click.echo("AMAZON CLI - INTERACTIVE MODE")
    click.echo("=" * 80)

    # Check session
    if session:
        cookies = session.get('cookies', [])
        auth = AmazonAuth(config)

        click.echo("\nVerifying saved session...")
        if auth.verify_session(cookies, headless=True):
            click.echo("✓ Session is valid!")
        else:
            click.echo("✗ Session expired.")
            session = None

    # Login if needed
    if not session:
        click.echo("\nNo valid session found. Please login.")
        email, password = config.get_credentials()

        if not email:
            email = click.prompt('Amazon email')
            password = click.prompt('Amazon password', hide_input=True)
            save_creds = click.confirm('Save credentials securely?')
        else:
            click.echo(f"Using saved credentials for: {email}")
            password = password or click.prompt('Amazon password', hide_input=True)
            save_creds = False

        auth = AmazonAuth(config)
        use_headless = click.confirm('Run in headless mode? (Select No if 2FA is required)', default=True)

        click.echo("\nLogging in...")
        success, cookies = auth.login(email, password, headless=use_headless)

        if not success:
            click.echo("✗ Login failed.")
            sys.exit(1)

        config.save_session(cookies)
        if save_creds:
            config.save_credentials(email, password)

        click.echo("✓ Login successful!")

    # Get orders
    cookies = config.load_session().get('cookies', [])
    orders_manager = AmazonOrders(config)

    click.echo("\nFetching your recent orders...")
    orders = orders_manager.get_recent_orders(cookies, headless=True)

    if not orders:
        click.echo("No orders found.")
        sys.exit(0)

    # Display orders
    display = orders_manager.format_orders_display(orders)
    click.echo(display)

    # Repurchase workflow
    if click.confirm('\nWould you like to repurchase an order?'):
        try:
            choice = get_user_choice(f"Select an order (1-{len(orders)}) or 0 to cancel: ", len(orders))
            if choice == 0:
                click.echo("Cancelled.")
                sys.exit(0)

            selected_order = orders[choice - 1]

            click.echo(f"\nSelected Order #{selected_order['order_number']}")
            click.echo(f"Items: {len(selected_order.get('items', []))}")
            click.echo(f"Original Total: {selected_order.get('total', 'N/A')}")

            if click.confirm('\nProceed with repurchase?'):
                navigate_checkout = click.confirm('Navigate to checkout page? (You will complete purchase manually)', default=False)

                purchase_manager = AmazonPurchase(config)
                success = purchase_manager.repurchase_order(
                    selected_order,
                    cookies,
                    headless=False,  # Show browser for repurchase
                    confirm=navigate_checkout
                )

                if success:
                    click.echo("\n✓ Repurchase completed!")
                else:
                    click.echo("\n✗ Repurchase failed.")

        except KeyboardInterrupt:
            click.echo("\n\nCancelled.")
            sys.exit(0)

    click.echo("\n" + "=" * 80)
    click.echo("Thank you for using Amazon CLI!")
    click.echo("=" * 80)

if __name__ == '__main__':
    cli()
