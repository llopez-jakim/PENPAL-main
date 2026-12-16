"""Names of the pages the main window can show."""
from enum import Enum


class Page(Enum):
    WELCOME = "welcome"
    HOME = "home"
    ABOUT = "about"
    CONTACT = "contact"
    PRIVACY = "privacy"
    TERMS = "terms"
    LOGIN = "login"
    SIGNUP = "signup"
    INTERESTS = "interests"
    MAIN = "main"
    FRIENDS = "friends"
    ACCOUNT = "account"
    CHANGE_AVATAR = "change_avatar"
