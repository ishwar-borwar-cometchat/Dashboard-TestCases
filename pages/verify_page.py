"""Verify Email page - handles 6-digit OTP verification."""

from pages.base_page import BasePage


class VerifyPage(BasePage):
    # Locators - 6 individual digit inputs
    DIGIT_INPUTS = "input[placeholder='-']"
    CONTINUE_BTN = "button:has-text('Continue')"
    RESEND_LINK = "a[href='/verify-account']"

    def __init__(self, page):
        super().__init__(page)

    def is_on_verify_page(self):
        """Check if we are on the verify account page."""
        return "/verify-account" in self.get_current_url()

    def enter_code(self, code):
        """Enter the 6-digit verification code."""
        if len(code) != 6 or not code.isdigit():
            print(f"ERROR: Invalid code '{code}'. Must be 6 digits.")
            return False

        print(f"Entering verification code: {code}")
        inputs = self.page.query_selector_all(self.DIGIT_INPUTS)

        if len(inputs) < 6:
            print(f"ERROR: Expected 6 input fields, found {len(inputs)}")
            return False

        for i, digit in enumerate(code):
            inputs[i].fill(digit)

        return True

    def click_continue(self):
        """Click the Continue button."""
        print("Clicking 'Continue'")
        self.page.click(self.CONTINUE_BTN)
        self.page.wait_for_timeout(5000)

    def verify_email(self, code):
        """Complete the full verification flow."""
        print(f"\n--- Starting email verification ---")
        self.take_screenshot("verify_before_code")
        success = self.enter_code(code)
        if not success:
            return
        self.take_screenshot("verify_after_code")
        self.click_continue()
        self.take_screenshot("verify_after_submit")
        print(f"After verification - landed on: {self.get_current_url()}")

    def resend_code(self):
        """Click resend link to get a new code."""
        print("Resending verification code...")
        self.page.click(self.RESEND_LINK)
        self.page.wait_for_timeout(3000)
