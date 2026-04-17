"""Session management - save and load full browser state."""

import json
import os

STATE_FILE = "session_state.json"


def save_session(context):
    """Save full browser state (cookies + localStorage) to file."""
    context.storage_state(path=STATE_FILE)
    print(f"Session state saved to {STATE_FILE}")


def load_session_context(browser, viewport):
    """Create a new browser context with saved session state."""
    if not has_saved_session():
        return browser.new_context(viewport=viewport)

    print(f"Loading saved session from {STATE_FILE}")
    return browser.new_context(
        viewport=viewport,
        storage_state=STATE_FILE,
    )


def has_saved_session():
    """Check if a saved session file exists."""
    return os.path.exists(STATE_FILE) and os.path.getsize(STATE_FILE) > 10
