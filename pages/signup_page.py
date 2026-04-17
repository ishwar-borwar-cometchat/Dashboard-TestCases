"""Signup page - handles CometChat account creation."""

from pages.base_page import BasePage


class SignupPage(BasePage):
    # Locators
    EMAIL_INPUT = "input[placeholder='Your work email']"
    TERMS_CHECKBOX = "input[type='checkbox']"
    CREATE_ACCOUNT_BTN = "button:has-text('Create Account')"
    GOOGLE_SIGNUP_BTN = "button:has-text('Sign up with Google')"
    GITHUB_SIGNUP_BTN = "button:has-text('Sign up with GitHub')"
    LOGIN_LINK = "a[href='/login']"

    def __init__(self, page):
        super().__init__(page)

    def is_on_signup_page(self):
        """Check if we are on the signup page."""
        return "/signup" in self.get_current_url()

    def enter_email(self, email):
        """Fill in the email field."""
        print(f"Entering email: {email}")
        self.page.fill(self.EMAIL_INPUT, email)

    def accept_terms(self):
        """Check the terms and privacy policy checkbox."""
        print("Accepting terms and privacy policy")
        checkbox = self.page.locator(self.TERMS_CHECKBOX)
        if not checkbox.is_checked():
            checkbox.click()

    def click_create_account(self):
        """Click the Create Account button."""
        print("Clicking 'Create Account'")
        self.page.click(self.CREATE_ACCOUNT_BTN)
        self.page.wait_for_timeout(5000)

    def signup_with_email(self, email):
        """Complete the full email signup flow."""
        print(f"\n--- Starting signup with email: {email} ---")
        self.enter_email(email)
        self.accept_terms()
        self.take_screenshot("signup_before_submit")
        self.click_create_account()
        self.take_screenshot("signup_after_submit")
        print(f"After signup - landed on: {self.get_current_url()}")

    def signup_with_google(self):
        """Click 'Sign up with Google' and wait for user to complete OAuth."""
        print("\n--- Starting Google OAuth signup ---")
        self.take_screenshot("before_google_signup")

        # Click the Google signup button
        print("Clicking 'Sign up with Google'...")
        self.page.click(self.GOOGLE_SIGNUP_BTN)
        self.page.wait_for_timeout(3000)

        # Check if a popup opened or if we redirected
        current_url = self.get_current_url()
        print(f"After clicking Google signup - URL: {current_url}")
        self.take_screenshot("google_auth_page")
        self.inspect_page()

        # Pause for user to complete Google login manually
        print("\n" + "=" * 60)
        print("MANUAL STEP: Please complete Google login in the browser.")
        print("Once you are logged in and redirected back, press Enter here.")
        print("=" * 60)
        input("Press Enter after completing Google login...")

        # Wait for redirect back to CometChat
        self.page.wait_for_timeout(5000)
        print(f"\nAfter Google auth - landed on: {self.get_current_url()}")
        self.take_screenshot("after_google_auth")

    def go_to_login(self):
        """Click the Log in link to go to login page."""
        print("Navigating to login page")
        self.page.click(self.LOGIN_LINK)
        self.page.wait_for_timeout(3000)
