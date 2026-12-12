import json
import os
from typing import Dict

# Use absolute path for cookies.json inside the data directory
# BASE_DIR points to the scraper root folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COOKIES_FILE = os.path.join(BASE_DIR, "data", "cookies.json")


def get_config_from_file() -> Dict[str, str]:
    """Read config/cookies from JSON file."""
    if os.path.exists(COOKIES_FILE):
        try:
            with open(COOKIES_FILE, "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading {COOKIES_FILE}: {e}")
    return {}


def save_config_to_file(config: Dict[str, str]):
    """Save config/cookies to JSON file."""
    try:
        with open(COOKIES_FILE, "w") as f:
            json.dump(config, f, indent=4)
    except Exception as e:
        print(f"Error writing {COOKIES_FILE}: {e}")


def get_cookies_headers() -> Dict[str, str]:
    """Get standard headers with cookies."""
    config = get_config_from_file()
    return {
        "Cookie": config.get("cookies", ""),
        "User-Agent": config.get("user_agent", ""),
    }


def save_cookies_from_response(cookie_data: Dict[str, str]):
    """Save new cookies/UA to file.

    Empty values are ignored so a failed/partial FlareSolverr response can never
    wipe a still-valid cf_clearance cookie.
    """
    config = get_config_from_file()
    cookies = cookie_data.get("cookies")
    user_agent = cookie_data.get("user_agent")
    if cookies:
        config["cookies"] = cookies
    if user_agent:
        config["user_agent"] = user_agent

    save_config_to_file(config)
