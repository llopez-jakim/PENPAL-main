"""Validation rules shared by the REST API and the desktop app."""
import re

SPECIAL_CHARACTERS = "!@#$%^&*()-_=+[]{};:'\",.<>?/\\|"
SOCIAL_LINK_PATTERN = re.compile(r"^(https?://)?(www\.)?[a-zA-Z0-9-]+\.[a-zA-Z]{2,6}(/[\w\-.]*)*$")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

MIN_AGE = 13
MIN_INTERESTS = 5
GENDERS = ("Male", "Female", "Neutral", "Other")
AVATARS = tuple(f"profile{number}.png" for number in range(1, 13))


def validate_password(password):
    """Return an error message, or None when the password is strong enough."""
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    if not any(char.isdigit() for char in password):
        return "Password must include at least one number."
    if not any(char.isupper() for char in password):
        return "Password must include at least one uppercase letter."
    if not any(char in SPECIAL_CHARACTERS for char in password):
        return "Password must include at least one special character."
    return None


def is_valid_social_link(link):
    return bool(SOCIAL_LINK_PATTERN.match(link))


def is_valid_email(email):
    return bool(EMAIL_PATTERN.match(email))
