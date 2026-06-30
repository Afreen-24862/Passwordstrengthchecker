"""
password_checker.py
--------------------
Core logic for evaluating password strength.

Contains the PasswordChecker class, which performs all analysis:
length, character variety, entropy, common-password detection,
and pattern/sequence detection. Returns a structured PasswordReport
that the rest of the application (CLI, web, tests) can consume.
"""

from __future__ import annotations

import math
import re
import string
from dataclasses import dataclass, field
from typing import List

from utils import COMMON_PASSWORDS, SEQUENTIAL_PATTERNS


@dataclass
class PasswordPolicy:
    """
    Configurable password policy used to evaluate passwords.

    Attributes:
        min_length: Minimum acceptable password length.
        recommended_length: Length considered "ideal" for full length score.
        require_upper: Whether uppercase letters are required for full score.
        require_lower: Whether lowercase letters are required for full score.
        require_digit: Whether digits are required for full score.
        require_special: Whether special characters are required for full score.
    """

    min_length: int = 8
    recommended_length: int = 12
    require_upper: bool = True
    require_lower: bool = True
    require_digit: bool = True
    require_special: bool = True


@dataclass
class PasswordReport:
    """
    Structured result of a password strength evaluation.

    Attributes:
        score: Overall score from 0 to 100.
        label: Human-readable strength classification.
        entropy_bits: Estimated entropy of the password in bits.
        reasons: List of human-readable explanations for the score.
        suggestions: List of actionable suggestions for improvement.
        checks: Dictionary of individual boolean checks performed.
    """

    score: int
    label: str
    entropy_bits: float
    reasons: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    checks: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        """Return the report as a plain dictionary (e.g. for JSON export)."""
        return {
            "score": self.score,
            "label": self.label,
            "entropy_bits": round(self.entropy_bits, 2),
            "reasons": self.reasons,
            "suggestions": self.suggestions,
            "checks": self.checks,
        }


class PasswordChecker:
    """
    Evaluates the strength of passwords against a configurable policy.

    Example:
        >>> checker = PasswordChecker()
        >>> report = checker.evaluate("Tr0ub4dor&3")
        >>> report.label
        'Strong'
    """

    SPECIAL_CHARS = string.punctuation

    def __init__(self, policy: PasswordPolicy | None = None) -> None:
        """
        Initialize the checker with a given policy (or the default policy).

        Args:
            policy: An optional PasswordPolicy. Uses defaults if not provided.
        """
        self.policy = policy or PasswordPolicy()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def evaluate(self, password: str) -> PasswordReport:
        """
        Evaluate a password and return a full PasswordReport.

        Args:
            password: The plaintext password to evaluate. Never logged
                or echoed by this method.

        Raises:
            ValueError: If the password is empty or not a string.

        Returns:
            A PasswordReport describing the password's strength.
        """
        if not isinstance(password, str):
            raise ValueError("Password must be a string.")
        if len(password) == 0:
            raise ValueError("Password cannot be empty.")

        checks = self._run_checks(password)
        score = self._calculate_score(password, checks)
        entropy = self._calculate_entropy(password)
        label = self._classify(score)
        reasons = self._build_reasons(checks, password)
        suggestions = self._build_suggestions(checks)

        return PasswordReport(
            score=score,
            label=label,
            entropy_bits=entropy,
            reasons=reasons,
            suggestions=suggestions,
            checks=checks,
        )

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _run_checks(self, password: str) -> dict:
        """Run all individual boolean/metric checks on the password."""
        length = len(password)
        lower = bool(re.search(r"[a-z]", password))
        upper = bool(re.search(r"[A-Z]", password))
        digit = bool(re.search(r"\d", password))
        special = any(ch in self.SPECIAL_CHARS for ch in password)

        has_repeats = bool(re.search(r"(.)\1{2,}", password))
        has_sequence = any(
            seq in password.lower() for seq in SEQUENTIAL_PATTERNS
        )
        is_common = password.lower() in COMMON_PASSWORDS

        return {
            "length": length,
            "meets_min_length": length >= self.policy.min_length,
            "meets_recommended_length": length >= self.policy.recommended_length,
            "has_lower": lower,
            "has_upper": upper,
            "has_digit": digit,
            "has_special": special,
            "has_repeats": has_repeats,
            "has_sequence": has_sequence,
            "is_common_password": is_common,
        }

    def _calculate_score(self, password: str, checks: dict) -> int:
        """
        Calculate a 0-100 score based on length, variety, entropy and
        penalties for weak patterns.
        """
        score = 0.0

        # Length contributes up to 30 points.
        if checks["meets_recommended_length"]:
            score += 30
        elif checks["meets_min_length"]:
            score += 18
        else:
            # Partial credit scaled by how close to min_length.
            score += max(0, (checks["length"] / self.policy.min_length) * 15)

        # Character variety contributes up to 40 points (10 each).
        variety_count = sum(
            [checks["has_lower"], checks["has_upper"], checks["has_digit"], checks["has_special"]]
        )
        score += variety_count * 10

        # Entropy contributes up to 30 points.
        entropy = self._calculate_entropy(password)
        score += min(30, (entropy / 80) * 30)

        # Penalties.
        if checks["has_repeats"]:
            score -= 10
        if checks["has_sequence"]:
            score -= 10
        if checks["is_common_password"]:
            score = 0  # Common passwords are always treated as critically weak.

        return int(max(0, min(100, round(score))))

    @staticmethod
    def _calculate_entropy(password: str) -> float:
        """
        Estimate password entropy in bits using the standard formula:
        entropy = length * log2(pool_size)

        The character pool size is determined by which character
        categories are present in the password.
        """
        pool = 0
        if re.search(r"[a-z]", password):
            pool += 26
        if re.search(r"[A-Z]", password):
            pool += 26
        if re.search(r"\d", password):
            pool += 10
        if any(ch in string.punctuation for ch in password):
            pool += len(string.punctuation)

        if pool == 0:
            return 0.0

        return len(password) * math.log2(pool)

    @staticmethod
    def _classify(score: int) -> str:
        """Map a numeric score to a strength label."""
        if score < 20:
            return "Very Weak"
        if score < 40:
            return "Weak"
        if score < 60:
            return "Moderate"
        if score < 80:
            return "Strong"
        return "Very Strong"

    def _build_reasons(self, checks: dict, password: str) -> List[str]:
        """Build human-readable explanations for why the score was given."""
        reasons = []

        if checks["meets_recommended_length"]:
            reasons.append(f"Length is {checks['length']} characters (meets recommended length).")
        elif checks["meets_min_length"]:
            reasons.append(f"Length is {checks['length']} characters (meets minimum, but short).")
        else:
            reasons.append(f"Length is only {checks['length']} characters (below minimum of {self.policy.min_length}).")

        variety_present = [
            name for name, present in [
                ("lowercase letters", checks["has_lower"]),
                ("uppercase letters", checks["has_upper"]),
                ("numbers", checks["has_digit"]),
                ("special characters", checks["has_special"]),
            ] if present
        ]
        if variety_present:
            reasons.append("Contains: " + ", ".join(variety_present) + ".")
        else:
            reasons.append("Contains only one character type.")

        if checks["has_repeats"]:
            reasons.append("Contains 3 or more repeated characters in a row.")
        if checks["has_sequence"]:
            reasons.append("Contains a common sequential pattern (e.g. '1234', 'qwerty').")
        if checks["is_common_password"]:
            reasons.append("Matches a known commonly-used password.")

        return reasons

    def _build_suggestions(self, checks: dict) -> List[str]:
        """Build actionable suggestions for improving the password."""
        suggestions = []

        if not checks["meets_recommended_length"]:
            suggestions.append(f"Use at least {self.policy.recommended_length} characters.")
        if not checks["has_lower"]:
            suggestions.append("Add lowercase letters.")
        if not checks["has_upper"]:
            suggestions.append("Add uppercase letters.")
        if not checks["has_digit"]:
            suggestions.append("Add numbers.")
        if not checks["has_special"]:
            suggestions.append("Add special characters (e.g. !, @, #, $).")
        if checks["has_repeats"]:
            suggestions.append("Avoid repeating the same character 3+ times in a row.")
        if checks["has_sequence"]:
            suggestions.append("Avoid sequential patterns like '1234' or 'qwerty'.")
        if checks["is_common_password"]:
            suggestions.append("Avoid common passwords; choose something unique and unpredictable.")

        if not suggestions:
            suggestions.append("Great job! This password meets all recommended criteria.")

        return suggestions
