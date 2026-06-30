"""
utils.py
--------
Shared constants and small utility helpers used across the project:
common-password list, sequential pattern list, colorized terminal
output helpers, and a simple text-based strength meter.
"""

from __future__ import annotations


# A representative set of extremely common / leaked passwords.
# In a real production system this would be loaded from a much larger
# external wordlist (e.g. "rockyou.txt"), but a curated subset is used
# here to keep the project self-contained and fast.
COMMON_PASSWORDS = {
    "password", "123456", "12345678", "qwerty", "abc123",
    "letmein", "monkey", "111111", "iloveyou", "admin",
    "welcome", "password1", "123456789", "12345", "1234567",
    "123123", "qwerty123", "1q2w3e4r", "dragon", "football",
    "baseball", "trustno1", "superman", "michael", "shadow",
}

# Common sequential / keyboard-walk substrings to detect.
SEQUENTIAL_PATTERNS = [
    "0123", "1234", "2345", "3456", "4567", "5678", "6789",
    "abcd", "bcde", "cdef", "qwerty", "asdf", "zxcv",
]


# ANSI color codes for terminal output. Falls back gracefully if the
# terminal doesn't support color (most modern terminals, including the
# VS Code integrated terminal, do).
class Colors:
    """ANSI escape codes for colorized terminal output."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    GREEN = "\033[92m"
    CYAN = "\033[96m"
    MAGENTA = "\033[95m"
    GREY = "\033[90m"


LABEL_COLORS = {
    "Very Weak": Colors.RED,
    "Weak": Colors.YELLOW,
    "Moderate": Colors.CYAN,
    "Strong": Colors.GREEN,
    "Very Strong": Colors.MAGENTA,
}


def colorize(text: str, color: str) -> str:
    """Wrap text in an ANSI color code, resetting afterward."""
    return f"{color}{text}{Colors.RESET}"


def strength_bar(score: int, width: int = 30) -> str:
    """
    Build a simple text-based progress bar representing a 0-100 score.

    Args:
        score: The score from 0 to 100.
        width: The total width of the bar in characters.

    Returns:
        A string like "[######------------] 30/100".
    """
    score = max(0, min(100, score))
    filled = int((score / 100) * width)
    bar = "#" * filled + "-" * (width - filled)
    return f"[{bar}] {score}/100"


def color_for_label(label: str) -> str:
    """Return the ANSI color code associated with a strength label."""
    return LABEL_COLORS.get(label, Colors.RESET)
