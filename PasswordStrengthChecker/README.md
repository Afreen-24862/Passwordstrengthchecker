# Password Strength Checker

**Task ID:** task1
A production-quality Python tool that evaluates password strength using
length, character variety, entropy, and weak-pattern detection — with both
a colorized command-line interface and an optional browser-based UI.

---

## Overview

This project analyzes a password and returns:

- A **0–100 score**
- A strength label: `Very Weak`, `Weak`, `Moderate`, `Strong`, `Very Strong`
- An **entropy estimate** in bits
- **Reasons** explaining why the password received its score
- **Specific suggestions** to improve the password

The password is **never displayed, logged, or stored in plain text**.

---

## Features

- Length, uppercase, lowercase, digit, and special-character checks
- Detection of common/leaked passwords
- Detection of repeated characters (`aaa`, `111`) and sequential patterns
  (`1234`, `qwerty`)
- Password entropy calculation
- Colorized terminal output with a visual strength meter
- Masked password input via `getpass` (nothing echoed to the screen)
- Evaluate multiple passwords in a single session
- Export session analysis to a text file (passwords themselves are never
  written)
- Session logging via Python's `logging` module (events only, no
  passwords)
- Configurable password policy (`PasswordPolicy` dataclass)
- Optional Flask web UI for use in a browser (e.g. Chrome)

---

## Folder Structure

```
PasswordStrengthChecker/
│
├── main.py                      # CLI entry point
├── web_app.py                   # Optional Flask web interface
├── password_checker.py          # Core evaluation logic (OOP)
├── utils.py                     # Constants, colors, strength bar
├── templates/
│   └── index.html               # Web UI template
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── .github/workflows/ci.yml     # GitHub Actions CI
├── tests/
│   └── test_password_checker.py
└── screenshots/
```

---

## Installation

1. **Clone or download** this project folder.
2. Open it in VS Code: `File → Open Folder...`
3. Open the integrated terminal: `` Ctrl+` `` (Windows/Linux) or `` Cmd+` `` (Mac).
4. Create a virtual environment (recommended):

   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # Mac/Linux
   ```

5. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

---

## Usage

### Run in the terminal (CLI)

```bash
python main.py
```

You'll be prompted to enter a password (input is hidden). The tool prints
a score, strength label, strength bar, reasons, and suggestions. You can
check multiple passwords in one session and optionally export the results.

### Run in the browser (Chrome)

```bash
python web_app.py
```

Then open **http://127.0.0.1:5000** in Chrome. Enter a password into the
form to see the same analysis rendered as a web page.

### Run the tests

```bash
pytest -v
```

---

## Example Output (CLI)

```
=== Password Strength Checker ===
Your password is never displayed or stored in plain text.
Type 'quit' at any prompt to exit.

Enter a password to check:

Strength: Strong
[######################--------] 75/100
Estimated entropy: 72.10 bits

Why this score:
  - Length is 11 characters (meets recommended length).
  - Contains: lowercase letters, uppercase letters, numbers, special characters.
  - Contains a common sequential pattern (e.g. '1234', 'qwerty').

Suggestions:
  - Avoid sequential patterns like '1234' or 'qwerty'.
```

---

## Screenshots

Add screenshots of the CLI and web UI here, e.g.:

```
screenshots/cli_output.png
screenshots/web_ui.png
```

---

## Technologies Used

- **Python 3.10+**
- **Flask** — optional browser-based UI
- **pytest** — unit testing
- **getpass**, **logging**, **dataclasses**, **re**, **math** — standard library

---

## Future Enhancements

- Integrate the [Have I Been Pwned](https://haveibeenpwned.com/API/v3) API
  to check passwords against real breach databases.
- Add a `--policy` CLI flag to load custom password policies from a JSON file.
- Add a password generator that creates strong passwords meeting the policy.
- Add internationalization (i18n) for suggestions/reasons.
- Package as a pip-installable CLI tool (`pipx install password-strength-checker`).

---

## Deploying to GitHub

1. Initialize git and commit:

   ```bash
   git init
   git add .
   git commit -m "Initial commit: Password Strength Checker"
   ```

2. Create a new repository on GitHub (via the website), then:

   ```bash
   git remote add origin https://github.com/<your-username>/PasswordStrengthChecker.git
   git branch -M main
   git push -u origin main
   ```

### GitHub Actions CI (optional, included)

A workflow at `.github/workflows/ci.yml` automatically runs `pytest` on
every push and pull request to `main`, across Python 3.10–3.13. No setup
required — it activates automatically once pushed to GitHub.

---

## Author

**Internship Task:** Password Strength Checker (Task ID: task1)
Built as a complete, internship-ready Python project with clean
architecture, full test coverage, and documentation.
