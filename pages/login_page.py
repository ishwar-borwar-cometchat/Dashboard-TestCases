"""Login page - handles CometChat authentication."""

from pages.base_page import BasePage


class LoginPage(BasePage):
    # Locators
    EMAIL_INPUT = "input[placeholder='Your work email']"
    PASSWORD_INPUT = "input[placeholder='Your password']"
    LOGIN_BTN = "button:has-text('Log in')"
    GOOGLE_SIGNIN_BTN = "button:has-text('Sign in with Google')"
    GITHUB_SIGNIN_BTN = "button:has-text('Sign in with GitHub')"
    FORGOT_PASSWORD_LINK = "a[href='/forgot-password']"
    SIGNUP_LINK = "a[href='/signup']"

    def __init__(self, page):
        super().__init__(page)

    def is_on_login_page(self):
        """Check if we are on the login page."""
        return "/login" in self.get_current_url()

    def enter_email(self, email):
        """Fill in the email field."""
        print(f"Entering email: {email}")
        self.page.fill(self.EMAIL_INPUT, email)

    def enter_password(self, password):
        """Fill in the password field."""
        print("Entering password: ****")
        self.page.fill(self.PASSWORD_INPUT, password)

    def click_login(self):
        """Click the Log in button."""
        print("Clicking 'Log in'")
        self.page.click(self.LOGIN_BTN)
        self.page.wait_for_timeout(5000)

    def login_with_email(self, email, password):
        """Complete the full email login flow."""
        print(f"\n--- Starting login with email: {email} ---")
        self.enter_email(email)
        self.enter_password(password)
        self.take_screenshot("login_before_submit")
        self.click_login()
        self.take_screenshot("login_after_submit")
        print(f"After login - landed on: {self.get_current_url()}")
