"""
web_app.py
----------
Optional Flask web interface for the Password Strength Checker.
Lets you run the checker in a browser (e.g. Chrome) instead of the
terminal. Evaluation logic is reused from password_checker.py, so
CLI and web stay in sync.

Run with:
    python web_app.py
Then open:
    http://127.0.0.1:5000 in Chrome.
"""

from __future__ import annotations

from flask import Flask, render_template, request

from password_checker import PasswordChecker, PasswordPolicy

app = Flask(__name__)
checker = PasswordChecker(PasswordPolicy())


@app.route("/", methods=["GET", "POST"])
def index():
    """Render the password checker form and, on submit, the result."""
    report = None
    error = None

    if request.method == "POST":
        password = request.form.get("password", "")
        try:
            report = checker.evaluate(password)
        except ValueError as exc:
            error = str(exc)

    return render_template("index.html", report=report, error=error)


if __name__ == "__main__":
    app.run(debug=True)
