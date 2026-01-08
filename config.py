"""Configuration management for Amazon CLI."""

import json
import os
from pathlib import Path
from typing import Optional
import keyring

class Config:
    """Manages configuration and session data."""

    def __init__(self):
        self.config_dir = Path.home() / '.amazon_cli'
        self.config_dir.mkdir(exist_ok=True)
        self.session_file = self.config_dir / 'session.json'
        self.config_file = self.config_dir / 'config.json'
        self.SERVICE_NAME = 'amazon_cli'

    def load_config(self) -> dict:
        """Load configuration from file."""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return {
            'amazon_domain': 'amazon.com',
            'headless': True,
            'timeout': 30000,
        }

    def save_config(self, config: dict):
        """Save configuration to file."""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)

    def get_credentials(self) -> tuple[Optional[str], Optional[str]]:
        """Retrieve credentials from keyring."""
        email = keyring.get_password(self.SERVICE_NAME, 'email')
        password = keyring.get_password(self.SERVICE_NAME, 'password')
        return email, password

    def save_credentials(self, email: str, password: str):
        """Store credentials in keyring."""
        keyring.set_password(self.SERVICE_NAME, 'email', email)
        keyring.set_password(self.SERVICE_NAME, 'password', password)

    def load_session(self) -> Optional[dict]:
        """Load session cookies from file."""
        if self.session_file.exists():
            with open(self.session_file, 'r') as f:
                return json.load(f)
        return None

    def save_session(self, cookies: list):
        """Save session cookies to file."""
        with open(self.session_file, 'w') as f:
            json.dump({
                'cookies': cookies
            }, f, indent=2)

    def clear_session(self):
        """Clear saved session."""
        if self.session_file.exists():
            self.session_file.unlink()

    def clear_credentials(self):
        """Clear saved credentials."""
        try:
            keyring.delete_password(self.SERVICE_NAME, 'email')
            keyring.delete_password(self.SERVICE_NAME, 'password')
        except keyring.errors.PasswordDeleteError:
            pass
