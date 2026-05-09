#!/usr/bin/env python3
"""
Login script for Kallidus Suite (mitie.kallidus-suite.com).
Requires: pip install playwright && python -m playwright install chromium
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

URL = "https://mitie.kallidus-suite.com"
USERNAME = "395816"
PASSWORD = "1(Kingsway)9"


def accept_cookies(page):
    """Dismiss the cookie consent modal if present."""
    selectors = [
        "button:has-text('Accept')",
        "button:has-text('Accept All')",
        "button:has-text('Allow')",
        "button:has-text('Allow All')",
        "button:has-text('OK')",
        "button:has-text('Agree')",
        "[id*='cookie'] button",
        "[class*='cookie'] button",
        "[id*='consent'] button",
        "[class*='consent'] button",
        "[id*='gdpr'] button",
        "[class*='gdpr'] button",
    ]
    for selector in selectors:
        try:
            btn = page.locator(selector).first
            if btn.is_visible(timeout=2000):
                btn.click()
                print(f"Dismissed cookie modal using: {selector}")
                page.wait_for_timeout(500)
                return
        except PlaywrightTimeoutError:
            continue
    print("No cookie modal detected (or already dismissed).")


def login(page):
    """Fill in and submit the login form."""
    # Try common username field selectors
    user_selectors = [
        "input[name='username']",
        "input[name='email']",
        "input[name='user']",
        "input[name='login']",
        "input[type='text']",
        "input[id*='user']",
        "input[id*='email']",
        "input[placeholder*='username' i]",
        "input[placeholder*='email' i]",
        "input[placeholder*='user' i]",
    ]
    pass_selectors = [
        "input[name='password']",
        "input[type='password']",
        "input[id*='password']",
        "input[id*='pass']",
    ]
    submit_selectors = [
        "button[type='submit']",
        "input[type='submit']",
        "button:has-text('Login')",
        "button:has-text('Log in')",
        "button:has-text('Sign in')",
        "button:has-text('Sign In')",
    ]

    username_field = None
    for sel in user_selectors:
        try:
            f = page.locator(sel).first
            if f.is_visible(timeout=2000):
                username_field = f
                print(f"Found username field: {sel}")
                break
        except PlaywrightTimeoutError:
            continue

    if not username_field:
        raise RuntimeError("Could not locate username input field.")

    username_field.click()
    username_field.fill(USERNAME)

    password_field = None
    for sel in pass_selectors:
        try:
            f = page.locator(sel).first
            if f.is_visible(timeout=2000):
                password_field = f
                print(f"Found password field: {sel}")
                break
        except PlaywrightTimeoutError:
            continue

    if not password_field:
        raise RuntimeError("Could not locate password input field.")

    password_field.click()
    password_field.fill(PASSWORD)

    submit_btn = None
    for sel in submit_selectors:
        try:
            b = page.locator(sel).first
            if b.is_visible(timeout=2000):
                submit_btn = b
                print(f"Found submit button: {sel}")
                break
        except PlaywrightTimeoutError:
            continue

    if submit_btn:
        submit_btn.click()
    else:
        # Fall back to pressing Enter in the password field
        print("No submit button found — pressing Enter.")
        password_field.press("Enter")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # set headless=True to run silently
        context = browser.new_context()
        page = context.new_page()

        print(f"Navigating to {URL} ...")
        page.goto(URL, wait_until="domcontentloaded", timeout=30000)

        # Give the page a moment to render any modals
        page.wait_for_timeout(1500)

        accept_cookies(page)

        print("Logging in ...")
        login(page)

        # Wait for navigation after login
        try:
            page.wait_for_url(lambda url: url != URL, timeout=15000)
        except PlaywrightTimeoutError:
            pass  # page may not redirect but still be logged in

        print(f"Done. Current URL: {page.url}")

        # Keep browser open so you can inspect the result
        input("Press Enter to close the browser...")
        browser.close()


if __name__ == "__main__":
    main()
