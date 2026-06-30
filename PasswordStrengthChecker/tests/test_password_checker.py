"""
test_password_checker.py
-------------------------
Unit tests for the PasswordChecker class, covering scoring, labeling,
entropy calculation, and edge cases.

Run with:
    pytest
"""

import sys
from pathlib import Path

import pytest

# Allow imports from the project root when running pytest from /tests.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from password_checker import PasswordChecker, PasswordPolicy


@pytest.fixture
def checker() -> PasswordChecker:
    """Provide a PasswordChecker with default policy for each test."""
    return PasswordChecker(PasswordPolicy())


# ---------------------------------------------------------------------
# Basic validation
# ---------------------------------------------------------------------

def test_empty_password_raises(checker):
    with pytest.raises(ValueError):
        checker.evaluate("")


def test_non_string_raises(checker):
    with pytest.raises(ValueError):
        checker.evaluate(12345678)  # type: ignore[arg-type]


# ---------------------------------------------------------------------
# Classification boundaries
# ---------------------------------------------------------------------

def test_common_password_is_very_weak(checker):
    report = checker.evaluate("password")
    assert report.label == "Very Weak"
    assert report.score == 0


def test_short_simple_password_is_weak_or_very_weak(checker):
    report = checker.evaluate("abc123")
    assert report.label in {"Very Weak", "Weak"}


def test_long_varied_password_is_strong_or_very_strong(checker):
    report = checker.evaluate("Tr0ub4dor&3xLongPass!")
    assert report.label in {"Strong", "Very Strong"}


def test_moderate_password(checker):
    report = checker.evaluate("Passw0rd")
    assert report.label in {"Weak", "Moderate", "Strong"}


# ---------------------------------------------------------------------
# Individual checks
# ---------------------------------------------------------------------

def test_detects_missing_uppercase(checker):
    report = checker.evaluate("alllowercase1!")
    assert any("uppercase" in s.lower() for s in report.suggestions)


def test_detects_missing_special_chars(checker):
    report = checker.evaluate("NoSpecialChars123")
    assert any("special" in s.lower() for s in report.suggestions)


def test_detects_repeated_characters(checker):
    report = checker.evaluate("Aaaa1111!!!!")
    assert report.checks["has_repeats"] is True


def test_detects_sequential_pattern(checker):
    report = checker.evaluate("MyPass1234!")
    assert report.checks["has_sequence"] is True


def test_detects_common_password_case_insensitive(checker):
    report = checker.evaluate("PaSsWoRd")
    assert report.checks["is_common_password"] is True


# ---------------------------------------------------------------------
# Entropy
# ---------------------------------------------------------------------

def test_entropy_increases_with_length(checker):
    short_report = checker.evaluate("Ab1!")
    long_report = checker.evaluate("Ab1!Ab1!Ab1!")
    assert long_report.entropy_bits > short_report.entropy_bits


def test_entropy_zero_only_for_empty_pool():
    # Entropy calculation directly: a password with no recognized
    # character classes (impossible for normal strings, so we test
    # via the static method with a minimal case) should never be
    # negative.
    entropy = PasswordChecker._calculate_entropy("aaaa")
    assert entropy >= 0


# ---------------------------------------------------------------------
# Score range
# ---------------------------------------------------------------------

@pytest.mark.parametrize("password", [
    "a", "Password1", "Sup3rDup3r$ecureP@ssw0rd!", "1234567890",
    "!!!!!!!!", "ThisIsAFairlyLongPassphrase",
])
def test_score_always_within_bounds(checker, password):
    report = checker.evaluate(password)
    assert 0 <= report.score <= 100


def test_custom_policy_min_length():
    policy = PasswordPolicy(min_length=20, recommended_length=24)
    strict_checker = PasswordChecker(policy)
    report = strict_checker.evaluate("Short1!")
    assert report.checks["meets_min_length"] is False
