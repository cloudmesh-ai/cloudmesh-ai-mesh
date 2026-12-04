#!/usr/bin/env python

import os
import subprocess
import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


BASE_URL = "http://localhost:4000"
UI_URL = f"{BASE_URL}/ui"

MASTER_KEY = os.environ["LITELLM_MASTER_KEY"]
UI_USERNAME = os.environ["LITELLM_UI_USERNAME"]
UI_PASSWORD = os.environ["LITELLM_UI_PASSWORD"]

CONFIG_FILE = Path("config.yaml")


def run(command):
    subprocess.run(command, check=True)


def start_stack():
    print("Starting LiteLLM + PostgreSQL...")
    run(["docker", "compose", "up", "-d"])


def wait_for_litellm():
    print("Waiting for LiteLLM...")

    import urllib.request

    for _ in range(120):
        try:
            urllib.request.urlopen(
                f"{BASE_URL}/health/liveliness",
                timeout=2,
            )
            print("LiteLLM is ready.")
            return
        except Exception:
            time.sleep(1)

    raise RuntimeError("LiteLLM did not become ready.")


def env_login_disabled():
    config = CONFIG_FILE.read_text()

    return "disable_env_credential_login: true" in config


def enable_db_login_only():
    config = CONFIG_FILE.read_text()

    if "disable_env_credential_login: true" in config:
        return

    if "general_settings:" in config:
        config = config.replace(
            "general_settings:",
            "general_settings:\n" "  disable_env_credential_login: true",
            1,
        )
    else:
        config += (
            "\n\n"
            "general_settings:\n"
            "  master_key: os.environ/LITELLM_MASTER_KEY\n"
            "  disable_env_credential_login: true\n"
        )

    CONFIG_FILE.write_text(config)

    print("Enabled DB-backed UI login.")


def restart_litellm():
    print("Restarting LiteLLM...")
    run(["docker", "compose", "restart", "litellm"])
    wait_for_litellm()


def create_driver():
    """Create a Selenium Chrome WebDriver instance.

    The driver is configured for headless operation, which is suitable for CI
    environments and the pre‑commit checks.  Additional arguments are added to
    improve stability inside containerised environments.
    """
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    # Initialise the Chrome driver with the configured options.
    driver = webdriver.Chrome(options=options)
    return driver


def find_login_fields(driver):
    # Use a WebDriverWait instance to locate the username and password fields.
    # The variable name is prefixed with an underscore to indicate intentional
    # usage only within this function and to silence flake8's "assigned but never used"
    # warning (F841).
    _wait = WebDriverWait(driver, 30)

    username = _wait.until(
        EC.presence_of_element_located(
            (
                By.XPATH,
                "//input["
                "contains(translate(@name,"
                "'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"
                "'user') or "
                "contains(translate(@placeholder,"
                "'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"
                "'user') or "
                "contains(translate(@aria-label,"
                "'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"
                "'user')"
                "]",
            )
        )
    )

    password = _wait.until(
        EC.presence_of_element_located(
            (
                By.XPATH,
                "//input[@type='password']",
            )
        )
    )

    return username, password


def login(driver, username, password):
    driver.get(UI_URL)

    time.sleep(1)

    # Already logged in.
    if "/login" not in driver.current_url.lower():
        return True

    username_input, password_input = find_login_fields(driver)

    username_input.clear()
    username_input.send_keys(username)

    password_input.clear()
    password_input.send_keys(password)

    password_input.send_keys(Keys.ENTER)

    WebDriverWait(driver, 30).until(lambda d: "/login" not in d.current_url.lower())

    return True


def bootstrap_admin(driver):
    print("Bootstrapping persistent LiteLLM admin...")

    # Temporary environment-credential login.
    login(driver, "admin", MASTER_KEY)

    print("Logged in using master key.")

    # Navigate to the user management page.
    driver.get(f"{BASE_URL}/ui/users")

    # Give React time to render.
    time.sleep(2)

    # Find Create User / Add User.
    buttons = driver.find_elements(By.TAG_NAME, "button")

    create_button = None

    for button in buttons:
        text = button.text.strip().lower()

        if "create user" in text or "add user" in text:
            create_button = button
            break

    if create_button is None:
        raise RuntimeError(
            "Could not find the LiteLLM 'Create User' button. "
            "The current LiteLLM UI may have changed."
        )

    create_button.click()

    time.sleep(1)

    # Dump visible inputs to make debugging easy if LiteLLM changes.
    inputs = driver.find_elements(By.TAG_NAME, "input")

    print(f"Found {len(inputs)} input fields.")

    username_input = None
    password_inputs = []

    for element in inputs:
        try:
            input_type = (element.get_attribute("type") or "").lower()
            name = (element.get_attribute("name") or "").lower()
            placeholder = (element.get_attribute("placeholder") or "").lower()
            aria = (element.get_attribute("aria-label") or "").lower()

            descriptor = f"{input_type} {name} {placeholder} {aria}"

            if input_type == "password":
                password_inputs.append(element)

            elif any(
                x in descriptor
                for x in [
                    "username",
                    "email",
                    "user name",
                ]
            ):
                if username_input is None:
                    username_input = element

        except Exception:
            pass

    if username_input is None:
        raise RuntimeError(
            "Could not find the username/email field in the "
            "LiteLLM user creation form."
        )

    username_input.clear()
    username_input.send_keys(UI_USERNAME)

    if not password_inputs:
        raise RuntimeError(
            "Could not find the password field in the " "LiteLLM user creation form."
        )

    password_inputs[0].clear()
    password_inputs[0].send_keys(UI_PASSWORD)

    if len(password_inputs) > 1:
        password_inputs[1].clear()
        password_inputs[1].send_keys(UI_PASSWORD)

    # Try to select an Admin/Proxy Admin role if present.
    elements = driver.find_elements(By.XPATH, "//*[self::button or self::div]")

    for element in elements:
        try:
            text = element.text.strip().lower()

            if text in {
                "admin",
                "proxy admin",
                "proxyadmin",
            }:
                try:
                    element.click()
                    break
                except Exception:
                    pass

        except Exception:
            pass

    # Find Create / Save / Submit.
    buttons = driver.find_elements(By.TAG_NAME, "button")

    submit = None

    for button in buttons:
        try:
            text = button.text.strip().lower()

            if text in {
                "create",
                "create user",
                "save",
                "submit",
            }:
                submit = button
                break
        except Exception:
            pass

    if submit is None:
        raise RuntimeError(
            "Could not find the submit button in the " "LiteLLM user creation form."
        )

    submit.click()

    time.sleep(2)

    print(f"Persistent admin '{UI_USERNAME}' created.")


def main():
    start_stack()
    wait_for_litellm()

    driver = create_driver()

    try:
        if not env_login_disabled():
            bootstrap_admin(driver)

            enable_db_login_only()

            restart_litellm()

        print("Logging into LiteLLM...")

        login(
            driver,
            UI_USERNAME,
            UI_PASSWORD,
        )

        print("")
        print("========================================")
        print(" LiteLLM UI ready")
        print("========================================")
        print("")
        print(f" URL:  {UI_URL}")
        print(f" User: {UI_USERNAME}")
        print("")
        print("Browser will remain open.")
        print("")

        # Keep Python alive so Chrome remains attached.
        while True:
            time.sleep(60)

    except KeyboardInterrupt:
        print("\nStopping.")
    except Exception:
        print("\nLiteLLM UI automation failed.")
        print(f"Current URL: {driver.current_url}")
        raise


if __name__ == "__main__":
    main()
