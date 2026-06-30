"""
main.py
-------
Command-line entry point for the Password Strength Checker.

Features:
    - Masked password input via getpass (password never echoed).
    - Colorized strength labels and a visual strength meter.
    - Detailed reasons and suggestions for each password.
    - Ability to evaluate multiple passwords in one session.
    - Export analysis results to a text file.
    - Logging of session events (not password contents) to a log file.
"""

from __future__ import annotations

import logging
import sys
from datetime import datetime
from getpass import getpass
from pathlib import Path

from password_checker import PasswordChecker, PasswordPolicy, PasswordReport
from utils import Colors, colorize, color_for_label, strength_bar

LOG_FILE = "password_checker.log"
EXPORT_FILE = "password_analysis_report.txt"


def setup_logging() -> None:
    """Configure logging to file. Never logs raw password content."""
    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )


def print_report(report: PasswordReport) -> None:
    """Pretty-print a PasswordReport to the terminal with color."""
    color = color_for_label(report.label)
    print()
    print(colorize(f"Strength: {report.label}", Colors.BOLD + color))
    print(strength_bar(report.score))
    print(f"Estimated entropy: {report.entropy_bits:.2f} bits")

    print(colorize("\nWhy this score:", Colors.BOLD))
    for reason in report.reasons:
        print(f"  - {reason}")

    print(colorize("\nSuggestions:", Colors.BOLD))
    for suggestion in report.suggestions:
        print(f"  - {suggestion}")
    print()


def export_reports(reports: list[tuple[int, PasswordReport]]) -> None:
    """
    Export all evaluated reports for this session to a text file.
    Passwords themselves are never written, only the analysis.
    """
    path = Path(EXPORT_FILE)
    with path.open("a", encoding="utf-8") as f:
        f.write(f"\n=== Session: {datetime.now().isoformat(timespec='seconds')} ===\n")
        for index, report in reports:
            f.write(f"\nPassword #{index}\n")
            f.write(f"  Score: {report.score}/100\n")
            f.write(f"  Strength: {report.label}\n")
            f.write(f"  Entropy: {report.entropy_bits:.2f} bits\n")
            f.write("  Reasons:\n")
            for r in report.reasons:
                f.write(f"    - {r}\n")
            f.write("  Suggestions:\n")
            for s in report.suggestions:
                f.write(f"    - {s}\n")
    print(colorize(f"\nReport exported to {EXPORT_FILE}\n", Colors.GREEN))


def get_password_input(prompt: str = "Enter a password to check: ") -> str:
    """
    Prompt the user for a password using getpass so it is never echoed
    to the terminal. Falls back to a visible prompt only if getpass
    fails (e.g. unsupported environment), with a warning.
    """
    try:
        return getpass(prompt)
    except Exception:
        print(colorize(
            "Warning: secure input not supported in this terminal; "
            "input will be visible.", Colors.YELLOW
        ))
        return input(prompt)


def main() -> None:
    """Run the interactive CLI session."""
    setup_logging()
    logging.info("Session started.")

    checker = PasswordChecker(PasswordPolicy())
    print(colorize("=== Password Strength Checker ===", Colors.BOLD + Colors.CYAN))
    print("Your password is never displayed or stored in plain text.")
    print("Type 'quit' at any prompt to exit.\n")

    session_reports: list[tuple[int, PasswordReport]] = []
    count = 0

    while True:
        pwd = get_password_input()
        if pwd.lower() == "quit":
            break

        try:
            report = checker.evaluate(pwd)
        except ValueError as exc:
            print(colorize(f"Error: {exc}", Colors.RED))
            logging.warning("Validation error: %s", exc)
            continue

        count += 1
        session_reports.append((count, report))
        print_report(report)
        logging.info("Password #%d evaluated. Score=%d Label=%s", count, report.score, report.label)

        again = input("Check another password? (y/n): ").strip().lower()
        if again != "y":
            break

    if session_reports:
        export_choice = input("Export this session's analysis to a text file? (y/n): ").strip().lower()
        if export_choice == "y":
            export_reports(session_reports)

    print(colorize("\nGoodbye!", Colors.CYAN))
    logging.info("Session ended. %d password(s) evaluated.", count)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(colorize("\n\nInterrupted. Goodbye!", Colors.YELLOW))
        sys.exit(0)
