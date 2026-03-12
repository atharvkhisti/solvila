"""
Solvila Configuration Module

Handles loading and saving broker configuration to ~/.solvila/config.json
"""

import json
import os
from pathlib import Path
from typing import Dict, Optional

from .logger import log


# Configuration directory and file paths
CONFIG_DIR = Path.home() / ".solvila"
CONFIG_FILE = CONFIG_DIR / "config.json"


class Config:
    """Manages Solace broker configuration."""

    def __init__(self):
        """Initialize configuration with default empty values."""
        self.host: str = ""
        self.vpn: str = ""
        self.username: str = ""
        self.password: str = ""

    def to_dict(self) -> Dict[str, str]:
        """Convert configuration to dictionary."""
        return {
            "host": self.host,
            "vpn": self.vpn,
            "username": self.username,
            "password": self.password
        }

    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> "Config":
        """Create configuration from dictionary."""
        config = cls()
        config.host = data.get("host", "")
        config.vpn = data.get("vpn", "")
        config.username = data.get("username", "")
        config.password = data.get("password", "")
        return config

    def is_valid(self) -> bool:
        """Check if all required configuration values are set."""
        return all([self.host, self.vpn, self.username, self.password])


def ensure_config_dir() -> None:
    """Create the configuration directory if it doesn't exist."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def save_config(config: Config) -> bool:
    """
    Save configuration to the config file.

    Returns True on success, False on failure.
    """
    try:
        ensure_config_dir()
        with open(CONFIG_FILE, "w") as f:
            json.dump(config.to_dict(), f, indent=2)
        return True
    except Exception as e:
        log.error(f"Failed to save configuration: {e}")
        return False


def load_config() -> Optional[Config]:
    """
    Load configuration from the config file.

    Returns Config object on success, None if file doesn't exist or is invalid.
    """
    if not CONFIG_FILE.exists():
        log.error("Configuration not found. Run 'solvila configure' first.")
        return None

    try:
        with open(CONFIG_FILE, "r") as f:
            data = json.load(f)

        config = Config.from_dict(data)

        if not config.is_valid():
            log.error("Invalid configuration. Run 'solvila configure' to fix.")
            return None

        return config
    except json.JSONDecodeError:
        log.error("Configuration file is corrupted. Run 'solvila configure' to fix.")
        return None
    except Exception as e:
        log.error(f"Failed to load configuration: {e}")
        return None


def config_exists() -> bool:
    """Check if configuration file exists."""
    return CONFIG_FILE.exists()
